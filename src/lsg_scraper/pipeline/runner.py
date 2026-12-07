"""Run a whole scrape for one site, or re-check a saved run, step by step.

A run has two steps. The download step (``download.py``) reads robots.txt,
downloads every page politely and saves it under ``cache/``. The check step
(``finish.py``) reads the pages, runs every check, and writes the CSV and the
ledger only if all pass. This module joins the two: it loads the settings,
makes the run's timestamps, and turns every error into a failed
``RunResult``, so the web UI and the command line never see an exception for
a failed run.

A re-check runs only the check step, on the pages of a saved run, and writes
the CSV and ledger just like a run does (spec C-02).
"""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

from lsg_scraper.config import ConfigError, SiteConfig, find_site_config, load_site_config
from lsg_scraper.fetching.errors import FetchError
from lsg_scraper.fetching.http_client import PoliteHttpClient
from lsg_scraper.fetching.page_cache import PageCache, load_saved_run
from lsg_scraper.pipeline.download import download_pages
from lsg_scraper.pipeline.finish import check_and_write
from lsg_scraper.pipeline.progress import ProgressReporter, ProgressSnapshot, RunState
from lsg_scraper.pipeline.run_types import RunPage, RunResult, TextGetter

# RunResult is listed so that "from lsg_scraper.pipeline.runner import
# RunResult" keeps working now that the class lives in run_types.py; mypy
# strict only accepts such a re-export when it is named here.
__all__ = ["RunResult", "list_site_ids", "recheck_saved_run", "run_site"]


def _utc_now() -> datetime:
    """Return the current time, in UTC.

    Returns:
        The current time with the UTC time zone attached.
    """
    return datetime.now(tz=UTC)


def _time_zone(utc_offset: str) -> timezone:
    """Turn a UTC offset such as ``+05:30`` into a time zone.

    The settings loader has already checked that the offset looks like
    ``+HH:MM`` or ``-HH:MM``.

    Args:
        utc_offset: The offset, for example ``+05:30``.

    Returns:
        The fixed time zone with that offset.
    """
    sign = -1 if utc_offset.startswith("-") else 1
    hours, minutes = utc_offset[1:].split(":")
    return timezone(sign * timedelta(hours=int(hours), minutes=int(minutes)))


def _load_settings(
    site_id: str, sites_dir: Path, now: Callable[[], datetime]
) -> tuple[SiteConfig, datetime]:
    """Load a site's settings and take the run's moment in its time zone.

    Args:
        site_id: The site to load.
        sites_dir: The folder holding the site settings files.
        now: Returns the current time.

    Returns:
        The settings, and the current time in the settings' time zone.

    Raises:
        ConfigError: If the settings file is missing or not valid.
    """
    config = load_site_config(find_site_config(site_id, sites_dir))
    moment = now().astimezone(_time_zone(config.output.timestamp_utc_offset))
    return config, moment


def _start(reporter: ProgressReporter) -> ProgressSnapshot:
    """Create the run's one progress snapshot and report it.

    Args:
        reporter: Receives progress updates.

    Returns:
        The snapshot, in the running state.
    """
    snapshot = ProgressSnapshot(state=RunState.RUNNING, status_text="Loading settings")
    reporter.report(snapshot)
    return snapshot


def _finish(result: RunResult, snapshot: ProgressSnapshot, reporter: ProgressReporter) -> RunResult:
    """Show the outcome in the snapshot, report it, and return the result.

    Args:
        result: The outcome of the run.
        snapshot: The run's progress.
        reporter: Receives progress updates.

    Returns:
        ``result``, unchanged.
    """
    if result.succeeded:
        snapshot.state = RunState.SUCCEEDED
        snapshot.status_text = "Saved"
    else:
        snapshot.state = RunState.FAILED
        # A failure message can have several lines (one per page); the status
        # shows only the first, the full message is in result_message.
        snapshot.status_text = f"Failed: {result.message.splitlines()[0]}"
    snapshot.result_message = result.message
    reporter.report(snapshot)
    return result


def list_site_ids(sites_dir: Path) -> list[str]:
    """Return the ids of all site settings files in ``sites_dir``, sorted.

    Only ``*.toml`` files directly in ``sites_dir`` count; the files are not
    opened.

    Args:
        sites_dir: The folder holding ``<site id>.toml`` files.

    Returns:
        The site ids, for example ``["lsgkerala_websites"]``.
    """
    return sorted(path.stem for path in sites_dir.glob("*.toml"))


def run_site(
    site_id: str,
    sites_dir: Path,
    project_root: Path,
    reporter: ProgressReporter,
    *,
    client: TextGetter | None = None,
    now: Callable[[], datetime] = _utc_now,
) -> RunResult:
    """Download, parse, check and save one site, reporting progress throughout.

    Steps: load settings; read robots.txt; download every page politely and
    save it under ``cache/<site id>/<run timestamp>/``; parse; build, sort and
    renumber records; run all checks; only if every check passes, write the
    CSV and append the ledger.

    Args:
        site_id: The site to run.
        sites_dir: The folder holding the site settings files.
        project_root: The project folder (``cache/`` and ``output/`` live here).
        reporter: Receives progress updates.
        client: Downloads the pages. Tests pass a fake; when None, a
            ``PoliteHttpClient`` is made from the settings.
        now: Returns the current time. Tests pass a fixed time.

    Returns:
        The outcome. A failed run gives ``succeeded=False``; nothing is
        raised for a failed run. A failed check writes nothing.
    """
    snapshot = _start(reporter)
    try:
        config, moment = _load_settings(site_id, sites_dir, now)
        # A folder name cannot hold ":", so the cache folder uses "-" in the time.
        cache = PageCache(
            project_root / "cache", config.site.id, moment.strftime("%Y-%m-%dT%H-%M-%S")
        )
        page_client = client if client is not None else PoliteHttpClient(config.fetch)
        pages = download_pages(config, page_client, cache, snapshot, reporter)
    except (ConfigError, FetchError, OSError, ValueError) as error:
        return _finish(
            RunResult(False, f"The run stopped: {error}", None, (), None), snapshot, reporter
        )

    result = check_and_write(
        config,
        pages,
        project_root / config.output.directory,
        moment.isoformat(timespec="seconds"),
        snapshot,
        reporter,
    )
    return _finish(result, snapshot, reporter)


def recheck_saved_run(
    site_id: str,
    sites_dir: Path,
    project_root: Path,
    run_directory: Path,
    reporter: ProgressReporter,
    *,
    now: Callable[[], datetime] = _utc_now,
) -> RunResult:
    """Run the check step on a saved run's pages, without downloading.

    The saved pages are checked exactly as in ``run_site``, and if every check
    passes the CSV and ledger are written, as for a run (spec C-02).

    Args:
        site_id: The site the saved run belongs to.
        sites_dir: The folder holding the site settings files.
        project_root: The project folder (``output/`` lives here).
        run_directory: The saved run's folder under ``cache/``.
        reporter: Receives progress updates.
        now: Returns the current time, for the ledger. Tests pass a fixed time.

    Returns:
        The outcome, as for ``run_site``. Nothing is raised for a failed re-check.
    """
    snapshot = _start(reporter)
    try:
        config, moment = _load_settings(site_id, sites_dir, now)
        saved = load_saved_run(run_directory)
    except (ConfigError, OSError, ValueError) as error:
        return _finish(
            RunResult(False, f"The re-check stopped: {error}", None, (), None), snapshot, reporter
        )

    # Saved pages have no URL; the saved file names them in messages instead.
    pages = [
        RunPage(index + 1, "", run_directory / f"page_{index:03d}.html", html)
        for index, html in saved
    ]
    snapshot.pages_done = len(pages)
    snapshot.pages_total = len(pages)

    result = check_and_write(
        config,
        pages,
        project_root / config.output.directory,
        moment.isoformat(timespec="seconds"),
        snapshot,
        reporter,
    )
    return _finish(result, snapshot, reporter)
