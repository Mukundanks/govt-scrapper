"""Tests for running a whole site, and re-checking a saved run, end to end."""

import shutil
from datetime import UTC, datetime
from pathlib import Path

from lsg_scraper.fetching.errors import FetchError
from lsg_scraper.output.csv_writer import read_csv
from lsg_scraper.pipeline.progress import ProgressSnapshot, RunState
from lsg_scraper.pipeline.runner import list_site_ids, recheck_saved_run, run_site

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REAL_SETTINGS = PROJECT_ROOT / "sites" / "lsgkerala_websites.toml"
SITE = "lsgkerala_websites"
ROBOTS_URL = "https://lsgkerala.gov.in/robots.txt"
PAGE_URL = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C{}"
RUN_FOLDER = "2026-12-07T14-30-00"
LEDGER_TIME = "2026-12-07T14:30:00+05:30"


def _nine_am_utc() -> datetime:
    # 09:00 UTC is 14:30 in India (UTC+05:30).
    return datetime(2026, 12, 7, 9, 0, 0, tzinfo=UTC)


def _sites_dir(tmp_path: Path) -> Path:
    """Copy the real settings, but expect the 3 rows of the fake pages."""
    text = REAL_SETTINGS.read_text(encoding="utf-8")
    text = text.replace("expected_total_rows = 1200", "expected_total_rows = 3")
    counts = "B = 152\nC = 6\nD = 14\nG = 941\nM = 87\n"
    assert counts in text
    text = text.replace(counts, "G = 3\n")
    sites = tmp_path / "sites"
    sites.mkdir()
    (sites / f"{SITE}.toml").write_text(text, encoding="utf-8")
    return sites


def _table(rows: list[tuple[str, str, str]]) -> str:
    body = "".join(
        f'<tr><td>{s}</td><td>{n}</td><td>{c}</td><td><a href="http://x/">{c.lower()}.example</a>'
        "</td></tr>"
        for s, n, c in rows
    )
    head = "<tr><th>Slno</th><th>Localbody Name</th><th>Localbody Code</th><th>Website</th></tr>"
    return f'<table class="responsive-enabled"><thead>{head}</thead><tbody>{body}</tbody></table>'


def _pages() -> dict[str, str]:
    next_1 = '<li class="pager__item--next"><a href="?page=%2C%2C%2C1">Next</a></li>'
    return {
        ROBOTS_URL: "User-agent: *\nDisallow: /user/login\n",
        PAGE_URL.format(0): _table([("1", "Gamma", "G000003"), ("2", "Alpha", "G000001")])
        + f"<ul>{next_1}</ul>",
        PAGE_URL.format(1): _table([("3", "Beta", "G000002")]),
    }


class FakeWeb:
    """Serves fixed texts by URL; anything else is an HTTP 404."""

    def __init__(self, texts: dict[str, str]) -> None:
        self.texts = texts

    def get_text(self, url: str) -> str:
        if url not in self.texts:
            raise FetchError(f"{url} answered with HTTP status 404, which is not retried.")
        return self.texts[url]


class Recorder:
    """Keeps the last snapshot and every status text."""

    def __init__(self) -> None:
        self.last: ProgressSnapshot | None = None
        self.statuses: list[str] = []

    def report(self, snapshot: ProgressSnapshot) -> None:
        self.last = snapshot
        if not self.statuses or self.statuses[-1] != snapshot.status_text:
            self.statuses.append(snapshot.status_text)


def test_list_site_ids(tmp_path: Path) -> None:
    (tmp_path / "b_site.toml").write_text("", encoding="utf-8")
    (tmp_path / "a_site.toml").write_text("", encoding="utf-8")
    (tmp_path / "README.md").write_text("", encoding="utf-8")
    assert list_site_ids(tmp_path) == ["a_site", "b_site"]
    assert list_site_ids(PROJECT_ROOT / "sites") == [SITE]


def test_run_site_downloads_checks_and_saves(tmp_path: Path) -> None:
    recorder = Recorder()
    result = run_site(
        SITE, _sites_dir(tmp_path), tmp_path, recorder, client=FakeWeb(_pages()), now=_nine_am_utc
    )
    csv_path = tmp_path / "output" / "localbody_codes_and_names.csv"
    assert result.succeeded, result.message
    assert result.csv_path == csv_path
    rows = read_csv(csv_path, "utf-8-sig")
    assert [row["Localbody Code"] for row in rows] == ["G000001", "G000002", "G000003"]
    ledger = read_csv(tmp_path / "output" / "localbody_codes_and_names_ledger.csv", "utf-8-sig")
    assert [(line["run_timestamp"], line["change_type"]) for line in ledger] == [
        (LEDGER_TIME, "initial_load")
    ]
    saved = tmp_path / "cache" / SITE / RUN_FOLDER
    assert sorted(path.name for path in saved.iterdir()) == ["page_000.html", "page_001.html"]
    assert recorder.last is not None
    assert recorder.last.state is RunState.SUCCEEDED
    assert recorder.last.result_message == result.message
    assert recorder.statuses[0] == "Loading settings"
    assert recorder.statuses[-1] == "Saved"


def test_run_site_that_cannot_download_fails_and_writes_nothing(tmp_path: Path) -> None:
    pages = _pages()
    del pages[ROBOTS_URL]
    recorder = Recorder()
    result = run_site(
        SITE, _sites_dir(tmp_path), tmp_path, recorder, client=FakeWeb(pages), now=_nine_am_utc
    )
    assert not result.succeeded
    assert result.message.startswith("The run stopped:")
    assert "robots.txt" in result.message
    assert result.validation is None
    assert not (tmp_path / "output").exists()
    assert recorder.last is not None
    assert recorder.last.state is RunState.FAILED
    assert recorder.statuses[-1] == f"Failed: {result.message}"


def test_run_site_with_unknown_site_fails_without_an_exception(tmp_path: Path) -> None:
    result = run_site(
        "no_such_site", _sites_dir(tmp_path), tmp_path, Recorder(), client=FakeWeb({})
    )
    assert not result.succeeded
    assert result.message.startswith("The run stopped:")


def test_failed_check_is_a_failed_run(tmp_path: Path) -> None:
    pages = _pages()
    # Serial number 5 instead of 3: a skipped or doubled page would look like this.
    pages[PAGE_URL.format(1)] = _table([("5", "Beta", "G000002")])
    result = run_site(
        SITE, _sites_dir(tmp_path), tmp_path, Recorder(), client=FakeWeb(pages), now=_nine_am_utc
    )
    assert not result.succeeded
    assert result.message == "Checks failed: Serial numbers. Nothing was written."
    assert result.validation is not None
    assert not (tmp_path / "output").exists()


def test_two_runs_in_the_same_second_do_not_mix(tmp_path: Path) -> None:
    sites = _sites_dir(tmp_path)
    first = run_site(SITE, sites, tmp_path, Recorder(), client=FakeWeb(_pages()), now=_nine_am_utc)
    second = run_site(SITE, sites, tmp_path, Recorder(), client=FakeWeb(_pages()), now=_nine_am_utc)
    assert first.succeeded
    assert not second.succeeded
    assert second.message.startswith("The run stopped:")


def test_recheck_saved_run_without_downloading(tmp_path: Path) -> None:
    sites = _sites_dir(tmp_path)
    run_site(SITE, sites, tmp_path, Recorder(), client=FakeWeb(_pages()), now=_nine_am_utc)
    shutil.rmtree(tmp_path / "output")
    recorder = Recorder()
    result = recheck_saved_run(
        SITE, sites, tmp_path, tmp_path / "cache" / SITE / RUN_FOLDER, recorder, now=_nine_am_utc
    )
    assert result.succeeded, result.message
    rows = read_csv(tmp_path / "output" / "localbody_codes_and_names.csv", "utf-8-sig")
    assert len(rows) == 3
    assert recorder.last is not None
    assert recorder.last.pages_done == 2
    assert recorder.last.pages_total == 2
    assert recorder.last.state is RunState.SUCCEEDED


def test_recheck_of_a_missing_folder_fails_without_an_exception(tmp_path: Path) -> None:
    result = recheck_saved_run(
        SITE, _sites_dir(tmp_path), tmp_path, tmp_path / "nothing", Recorder()
    )
    assert not result.succeeded
    assert result.message.startswith("The re-check stopped:")
