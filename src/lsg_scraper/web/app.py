"""The Flask app behind the local web UI.

Routes:

- ``GET /``: the one HTML page (``templates/index.html``), given the sorted
  list of site ids for its drop-down.
- ``POST /start``: start a run of one site in a background thread. Only one
  run at a time.
- ``GET /status``: the current run (or the last one) as JSON. The page asks
  for it every second.

The exact JSON of each route is the "Web contract" in this folder's README.

Four safety rules keep the UI private to the person at this computer:

1. Only the Host names ``127.0.0.1`` and ``localhost`` are answered; Flask
   refuses any other with HTTP 400. This stops "DNS rebinding", where another
   website points its own domain name at 127.0.0.1 so that its scripts can
   read this app as if it were the same website.
2. ``POST /start`` needs the header ``X-LSG-Scraper: start``. A browser lets
   another website send a plain form to this app, but not with a custom
   header, so another website open in the same browser cannot start a run.
3. Every answer carries a strict Content-Security-Policy: the page may only
   use this app's own script, styles and requests, never inline code or
   files from other websites.
4. The page shows text from the scraped site only as text, never as HTML
   (that rule lives in ``static/app.js``).
"""

import threading
from collections.abc import Callable
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

from lsg_scraper.pipeline.progress import ProgressReporter, ProgressSnapshot, RunState
from lsg_scraper.pipeline.runner import RunResult, list_site_ids, run_site

RunFunction = Callable[[str, Path, Path, ProgressReporter], RunResult]
"""Runs one site, like ``run_site(site_id, sites_dir, project_root, reporter)``."""

BackgroundStarter = Callable[[Callable[[], None]], None]
"""Starts a job (a function without arguments) so that it runs in the background."""

TRUSTED_HOSTS = ["127.0.0.1", "localhost"]
START_HEADER = "X-LSG-Scraper"
START_HEADER_VALUE = "start"
CONTENT_SECURITY_POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
    "img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)

# The JSON object of GET /status, as a dict (see the web contract).
_Status = dict[str, object]


def _start_thread(job: Callable[[], None]) -> None:
    """Run ``job`` in a new background thread and return at once.

    The thread is a daemon thread, so Ctrl+C on the server also stops a run
    that is still going. That is safe: the CSV and the ledger are written
    atomically, so a stopped run leaves them unchanged.

    Args:
        job: The work to do in the background.
    """
    threading.Thread(target=job, name="lsg-scraper-run", daemon=True).start()


def create_app(
    sites_dir: Path,
    project_root: Path,
    *,
    run_function: RunFunction = run_site,
    start_in_background: BackgroundStarter = _start_thread,
) -> Flask:
    """Build the Flask app with its three routes and its safety headers.

    Args:
        sites_dir: The folder holding the site settings files.
        project_root: The project folder (``cache/`` and ``output/`` live here).
        run_function: Runs one site. Tests pass a fake.
        start_in_background: Starts a run's job. Tests pass one that runs the
            job at once, so they need no thread.

    Returns:
        The configured Flask app.
    """
    # Flask finds templates/ and static/ next to this file.
    app = Flask(__name__)
    # Flask 3.1 answers any other Host with HTTP 400 by itself (safety rule 1).
    app.config["TRUSTED_HOSTS"] = TRUSTED_HOSTS
    tracker = _RunTracker()

    @app.after_request
    def add_safety_headers(response: Response) -> Response:
        """Add the safety headers to every answer.

        Args:
            response: The answer about to be sent.

        Returns:
            The same answer, with the headers set.
        """
        response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        # The status changes all the time; never let the browser keep an old copy.
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def index() -> str:
        """Render the page with the current list of sites.

        Returns:
            The page's HTML.
        """
        # Read on every request, so a new settings file shows after a reload.
        return render_template("index.html", site_ids=list_site_ids(sites_dir))

    @app.get("/status")
    def status() -> Response:
        """Answer with the current status.

        Returns:
            The status as JSON, every field of the contract present.
        """
        return jsonify(tracker.current())

    @app.post("/start")
    def start() -> tuple[Response, int]:
        """Check the request and start a run in the background.

        Returns:
            202 with the site id when the run started; otherwise 403, 400 or
            409 with an error message (see the web contract).
        """
        if request.headers.get(START_HEADER) != START_HEADER_VALUE:
            return _error("The X-LSG-Scraper header is missing.", 403)
        body = request.get_json(silent=True)
        site_id = body.get("site_id") if isinstance(body, dict) else None
        # Only an id from the list is accepted, so the id is never used as a
        # path as given (for example "../something").
        if not isinstance(site_id, str) or site_id not in list_site_ids(sites_dir):
            return _error("Unknown site.", 400)
        if not tracker.try_start(site_id):
            return _error("A run is already going.", 409)
        start_in_background(_run_job(app, tracker, run_function, site_id, sites_dir, project_root))
        return jsonify({"started": site_id}), 202

    return app


def serve(sites_dir: Path, project_root: Path, port: int = 5000) -> None:
    """Start the web UI and serve it until stopped (Ctrl+C).

    Binds to ``127.0.0.1`` only, so other computers cannot reach it, and
    keeps Flask debug mode off. Flask prints the address itself.

    Args:
        sites_dir: The folder holding the site settings files.
        project_root: The project folder.
        port: The local port to listen on.
    """
    app = create_app(sites_dir, project_root)
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False, threaded=True)


def _error(message: str, status_code: int) -> tuple[Response, int]:
    """Build an error answer of the web contract.

    Args:
        message: The error text for the page.
        status_code: The HTTP status code.

    Returns:
        The JSON body ``{"error": message}`` and the status code.
    """
    return jsonify({"error": message}), status_code


def _run_job(
    app: Flask,
    tracker: "_RunTracker",
    run_function: RunFunction,
    site_id: str,
    sites_dir: Path,
    project_root: Path,
) -> Callable[[], None]:
    """Make the job that runs one site and records its outcome in ``tracker``.

    Args:
        app: The app, for its logger.
        tracker: Receives the progress and the outcome.
        run_function: Runs the site.
        site_id: The site to run.
        sites_dir: The folder holding the site settings files.
        project_root: The project folder.

    Returns:
        A function without arguments, for the background starter.
    """

    def job() -> None:
        """Run the site, then record the result or the unexpected error."""
        # run_site returns a failed result instead of raising, so an exception
        # here is a bug. Catch it anyway so the page shows "failed" and a new
        # run can start, instead of "running" for ever.
        try:
            result = run_function(site_id, sites_dir, project_root, tracker)
        except Exception as error:
            app.logger.exception("The run of %s stopped with an unexpected error", site_id)
            tracker.fail(error)
            return
        tracker.finish(result)

    return job


class _RunTracker:
    """Keeps the status of the current (or last) run; the run's ProgressReporter.

    The run reports from its own thread while ``/status`` reads from the
    server's threads, so one lock guards every read and change. Each change
    builds a new status dict and stores it in place of the old one; a stored
    dict is never changed afterwards. So ``current()`` can hand the dict out
    and ``/status`` can turn it into JSON after the lock is released, without
    seeing half of a change.
    """

    def __init__(self) -> None:
        """Start idle: no run yet, the status of a fresh snapshot."""
        self._lock = threading.Lock()
        self._site_id: str | None = None
        self._running = False
        self._status: _Status = _status_from_snapshot(None, ProgressSnapshot())

    def current(self) -> _Status:
        """Return the current status.

        Returns:
            The status dict; the caller must not change it.
        """
        with self._lock:
            return self._status

    def try_start(self, site_id: str) -> bool:
        """Mark a run of ``site_id`` as going, unless one is going already.

        Args:
            site_id: The site about to run.

        Returns:
            True if the run may start; False if another run is going.
        """
        with self._lock:
            if self._running:
                return False
            self._running = True
            self._site_id = site_id
            starting = ProgressSnapshot(state=RunState.RUNNING, status_text="Starting")
            self._status = _status_from_snapshot(site_id, starting)
            return True

    def report(self, snapshot: ProgressSnapshot) -> None:
        """Replace the status with the run's latest progress.

        Called in the run's thread, so the snapshot does not change while it
        is read here.

        Args:
            snapshot: The current progress of the run.
        """
        with self._lock:
            self._status = _status_from_snapshot(self._site_id, snapshot)

    def finish(self, result: RunResult) -> None:
        """Add the check results to the status and allow a new run.

        Every other field stays as the run's last report left it.

        Args:
            result: The outcome of the run.
        """
        checks: list[dict[str, object]] = []
        if result.validation is not None:
            checks = [
                {
                    "name": check.name,
                    "passed": check.passed,
                    "expected": check.expected,
                    "found": check.found,
                    "detail": check.detail,
                }
                for check in result.validation.results
            ]
        with self._lock:
            self._status = {**self._status, "checks": checks}
            self._running = False

    def fail(self, error: Exception) -> None:
        """Show a run that raised as failed, and allow a new run.

        Args:
            error: The exception the run raised.
        """
        failed = ProgressSnapshot(
            state=RunState.FAILED,
            status_text="Failed: unexpected error",
            result_message=f"The run stopped with an unexpected error: {error!r}",
        )
        with self._lock:
            self._status = _status_from_snapshot(self._site_id, failed)
            self._running = False


def _status_from_snapshot(site_id: str | None, snapshot: ProgressSnapshot) -> _Status:
    """Build the ``/status`` object of the web contract from a snapshot.

    Args:
        site_id: The site of the run, or None before the first run.
        snapshot: The run's progress.

    Returns:
        A new status dict, with ``checks`` empty (they come only at the end).
    """
    # The columns are the first record's keys, in output order.
    columns = list(snapshot.records[0]) if snapshot.records else []
    return {
        "site_id": site_id,
        "state": snapshot.state.value,
        "status_text": snapshot.status_text,
        "pages_done": snapshot.pages_done,
        "pages_total": snapshot.pages_total,
        "current_url": snapshot.current_url,
        "rows_collected": snapshot.rows_collected,
        "expected_total_rows": snapshot.expected_total_rows,
        "prefix_counts": [
            {
                "letter": letter,
                "expected": expected,
                "found": snapshot.prefix_counts_found.get(letter, 0),
            }
            for letter, expected in snapshot.prefix_counts_expected.items()
        ],
        "columns": columns,
        "rows": [[record[column] for column in columns] for record in snapshot.records],
        "result_message": snapshot.result_message,
        "checks": [],
    }
