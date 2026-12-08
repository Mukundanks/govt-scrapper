"""Tests for the Flask app of the local web UI (routes, safety, background run)."""

import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import flask
import pytest
from flask import Flask
from flask.testing import FlaskClient

from lsg_scraper.pipeline.progress import ProgressReporter, ProgressSnapshot, RunState
from lsg_scraper.pipeline.runner import RunResult
from lsg_scraper.validation.checks import CheckResult, ValidationReport
from lsg_scraper.web import app as web_app

START_HEADERS = {"X-LSG-Scraper": "start"}

IDLE_STATUS: dict[str, object] = {
    "site_id": None,
    "state": "idle",
    "status_text": "Waiting",
    "pages_done": 0,
    "pages_total": None,
    "current_url": None,
    "rows_collected": 0,
    "expected_total_rows": None,
    "prefix_counts": [],
    "columns": [],
    "rows": [],
    "result_message": None,
    "checks": [],
}

RunFunction = Callable[[str, Path, Path, ProgressReporter], RunResult]


def _run_at_once(job: Callable[[], None]) -> None:
    job()


def _sites(tmp_path: Path) -> Path:
    sites_dir = tmp_path / "sites"
    sites_dir.mkdir()
    for site_id in ("b_site", "a_site"):
        (sites_dir / f"{site_id}.toml").write_text("", encoding="utf-8")
    return sites_dir


def _app(
    tmp_path: Path,
    run_function: RunFunction,
    start_in_background: Callable[[Callable[[], None]], None] = _run_at_once,
) -> Flask:
    return web_app.create_app(
        _sites(tmp_path),
        tmp_path,
        run_function=run_function,
        start_in_background=start_in_background,
    )


def _never_run(
    site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
) -> RunResult:
    raise AssertionError("the run must not start")


def _start(client: FlaskClient, site_id: str = "a_site") -> Any:
    return client.post("/start", json={"site_id": site_id}, headers=START_HEADERS)


def _succeeding_run(calls: list[tuple[str, Path, Path]]) -> RunFunction:
    def run(
        site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
    ) -> RunResult:
        calls.append((site_id, sites_dir, project_root))
        snapshot = ProgressSnapshot(state=RunState.RUNNING, status_text="Fetching page 1 of 2")
        snapshot.pages_total = 2
        snapshot.current_url = "https://example.test/list?page=0"
        reporter.report(snapshot)
        snapshot.pages_done = 2
        snapshot.current_url = None
        snapshot.status_text = "Checking counts"
        snapshot.rows_collected = 2
        snapshot.expected_total_rows = 2
        snapshot.prefix_counts_expected = {"G": 1, "B": 1}
        snapshot.prefix_counts_found = {"G": 1, "B": 1}
        snapshot.records = [
            {"Slno": "1", "Code": "B01", "Name": "<b>Alpha</b>"},
            {"Slno": "2", "Code": "G01", "Name": "Beta"},
        ]
        reporter.report(snapshot)
        snapshot.state = RunState.SUCCEEDED
        snapshot.status_text = "Saved"
        snapshot.result_message = "Saved 2 rows to out.csv. Ledger: 2 added, 0 removed, 0 changed."
        reporter.report(snapshot)
        report = ValidationReport(
            (
                CheckResult("Total rows", True, "2", "2", ""),
                CheckResult("Count B", True, "1", "1", ""),
            )
        )
        return RunResult(True, "Saved", Path("out.csv"), (), report)

    return run


def test_status_is_idle_before_any_run(tmp_path: Path) -> None:
    client = _app(tmp_path, _never_run).test_client()
    response = client.get("/status")
    assert response.status_code == 200
    assert response.get_json() == IDLE_STATUS


def test_page_gets_the_sorted_site_ids(tmp_path: Path) -> None:
    app = _app(tmp_path, _never_run)
    rendered: list[dict[str, Any]] = []

    def record(sender: Flask, template: Any, context: dict[str, Any], **extra: Any) -> None:
        rendered.append(context)

    with flask.template_rendered.connected_to(record, app):
        response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert [context["site_ids"] for context in rendered] == [["a_site", "b_site"]]


@pytest.mark.parametrize(("method", "path"), [("GET", "/"), ("GET", "/status"), ("POST", "/start")])
def test_every_answer_has_the_safety_headers(tmp_path: Path, method: str, path: str) -> None:
    client = _app(tmp_path, _never_run).test_client()
    response = client.open(path, method=method)
    assert response.headers["Content-Security-Policy"] == web_app.CONTENT_SECURITY_POLICY
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert response.headers["Cache-Control"] == "no-store"


def test_content_security_policy_allows_only_own_files() -> None:
    policy = web_app.CONTENT_SECURITY_POLICY
    assert "default-src 'none'" in policy
    assert "script-src 'self';" in policy
    assert "unsafe" not in policy
    assert "http" not in policy


@pytest.mark.parametrize("host", ["evil.example", "localhost.evil.example", "192.168.1.5"])
def test_other_host_names_are_refused(tmp_path: Path, host: str) -> None:
    client = _app(tmp_path, _never_run).test_client()
    assert client.get("/status", headers={"Host": host}).status_code == 400
    assert client.get("/", headers={"Host": host}).status_code == 400


@pytest.mark.parametrize("host", ["127.0.0.1:5000", "localhost:8080", "localhost"])
def test_local_host_names_are_answered(tmp_path: Path, host: str) -> None:
    client = _app(tmp_path, _never_run).test_client()
    assert client.get("/status", headers={"Host": host}).status_code == 200


@pytest.mark.parametrize(
    "headers", [{}, {"X-LSG-Scraper": "yes"}, {"X-Requested-With": "XMLHttpRequest"}]
)
def test_start_without_the_header_is_refused(tmp_path: Path, headers: dict[str, str]) -> None:
    client = _app(tmp_path, _never_run).test_client()
    response = client.post("/start", json={"site_id": "a_site"}, headers=headers)
    assert response.status_code == 403
    assert response.get_json() == {"error": "The X-LSG-Scraper header is missing."}
    assert client.get("/status").get_json() == IDLE_STATUS


@pytest.mark.parametrize(
    "body", [{"site_id": "c_site"}, {"site_id": "../a_site"}, {"site_id": 1}, {}, ["a_site"]]
)
def test_start_with_an_unknown_site_is_refused(tmp_path: Path, body: object) -> None:
    client = _app(tmp_path, _never_run).test_client()
    response = client.post("/start", json=body, headers=START_HEADERS)
    assert response.status_code == 400
    assert response.get_json() == {"error": "Unknown site."}


def test_start_with_a_form_body_is_refused(tmp_path: Path) -> None:
    client = _app(tmp_path, _never_run).test_client()
    response = client.post("/start", data={"site_id": "a_site"}, headers=START_HEADERS)
    assert response.status_code == 400


def test_get_is_not_allowed_on_start(tmp_path: Path) -> None:
    client = _app(tmp_path, _never_run).test_client()
    assert client.get("/start").status_code == 405


def test_successful_run_shows_rows_counts_and_checks(tmp_path: Path) -> None:
    calls: list[tuple[str, Path, Path]] = []
    client = _app(tmp_path, _succeeding_run(calls)).test_client()
    response = _start(client)
    assert response.status_code == 202
    assert response.get_json() == {"started": "a_site"}
    assert calls == [("a_site", tmp_path / "sites", tmp_path)]
    assert client.get("/status").get_json() == {
        "site_id": "a_site",
        "state": "succeeded",
        "status_text": "Saved",
        "pages_done": 2,
        "pages_total": 2,
        "current_url": None,
        "rows_collected": 2,
        "expected_total_rows": 2,
        "prefix_counts": [
            {"letter": "G", "expected": 1, "found": 1},
            {"letter": "B", "expected": 1, "found": 1},
        ],
        "columns": ["Slno", "Code", "Name"],
        "rows": [["1", "B01", "<b>Alpha</b>"], ["2", "G01", "Beta"]],
        "result_message": "Saved 2 rows to out.csv. Ledger: 2 added, 0 removed, 0 changed.",
        "checks": [
            {"name": "Total rows", "passed": True, "expected": "2", "found": "2", "detail": ""},
            {"name": "Count B", "passed": True, "expected": "1", "found": "1", "detail": ""},
        ],
    }


def test_failed_run_before_the_checks_has_no_check_results(tmp_path: Path) -> None:
    def run(
        site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
    ) -> RunResult:
        snapshot = ProgressSnapshot(
            state=RunState.FAILED,
            status_text="Failed: robots.txt could not be read",
            result_message="robots.txt could not be read",
        )
        reporter.report(snapshot)
        return RunResult(False, "robots.txt could not be read", None, (), None)

    client = _app(tmp_path, run).test_client()
    assert _start(client).status_code == 202
    status = client.get("/status").get_json()
    assert status["state"] == "failed"
    assert status["status_text"] == "Failed: robots.txt could not be read"
    assert status["checks"] == []


def test_a_run_that_raises_shows_failed_and_allows_a_new_run(tmp_path: Path) -> None:
    attempts: list[str] = []

    def run(
        site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
    ) -> RunResult:
        attempts.append(site_id)
        raise ValueError("boom")

    client = _app(tmp_path, run).test_client()
    assert _start(client).status_code == 202
    status = client.get("/status").get_json()
    assert status["state"] == "failed"
    assert status["status_text"] == "Failed: unexpected error"
    assert status["result_message"] == (
        "The run stopped with an unexpected error: ValueError('boom')"
    )
    assert _start(client, "b_site").status_code == 202
    assert attempts == ["a_site", "b_site"]


def _wait_until_not_running(client: FlaskClient) -> dict[str, Any]:
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        status: dict[str, Any] = client.get("/status").get_json()
        if status["state"] != "running":
            return status
        time.sleep(0.01)
    raise AssertionError("the run did not finish within 5 seconds")


@pytest.fixture
def release() -> Iterator[threading.Event]:
    event = threading.Event()
    yield event
    # Never leave a background run waiting, even when a test fails.
    event.set()


def test_only_one_run_at_a_time_in_a_real_thread(tmp_path: Path, release: threading.Event) -> None:
    running = threading.Event()

    def run(
        site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
    ) -> RunResult:
        reporter.report(ProgressSnapshot(state=RunState.RUNNING, status_text="Reading robots.txt"))
        running.set()
        release.wait(timeout=5)
        snapshot = ProgressSnapshot(state=RunState.SUCCEEDED, status_text="Saved")
        reporter.report(snapshot)
        return RunResult(True, "Saved", None, (), None)

    client = web_app.create_app(_sites(tmp_path), tmp_path, run_function=run).test_client()
    assert _start(client).status_code == 202
    assert running.wait(timeout=5)
    status = client.get("/status").get_json()
    assert (status["site_id"], status["state"], status["status_text"]) == (
        "a_site",
        "running",
        "Reading robots.txt",
    )
    second = _start(client, "b_site")
    assert second.status_code == 409
    assert second.get_json() == {"error": "A run is already going."}
    release.set()
    assert _wait_until_not_running(client)["state"] == "succeeded"
    # The run's thread may still be finishing; a new start succeeds once it has.
    deadline = time.monotonic() + 5
    while _start(client, "b_site").status_code == 409:
        assert time.monotonic() < deadline, "a new run could not start"
        time.sleep(0.01)


def test_serve_listens_on_localhost_only_with_debug_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[dict[str, object]] = []

    def fake_run(self: Flask, **kwargs: object) -> None:
        calls.append(kwargs)

    monkeypatch.setattr(Flask, "run", fake_run)
    web_app.serve(tmp_path / "sites", tmp_path, port=5050)
    assert calls == [
        {
            "host": "127.0.0.1",
            "port": 5050,
            "debug": False,
            "use_reloader": False,
            "threaded": True,
        }
    ]
