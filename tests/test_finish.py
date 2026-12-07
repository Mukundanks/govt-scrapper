"""Tests for the check step: tables, checks, and writing the CSV and ledger."""

import dataclasses
from pathlib import Path

from lsg_scraper.config import SiteConfig, load_site_config
from lsg_scraper.output.csv_writer import read_csv
from lsg_scraper.pipeline.finish import check_and_write
from lsg_scraper.pipeline.progress import ProgressSnapshot
from lsg_scraper.pipeline.run_types import RunPage, RunResult

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
TIME = "2026-12-07T14:30:00+05:30"
LATER = "2026-12-08T09:00:00+05:30"
Row = tuple[str, str, str, str]
ROWS: list[Row] = [
    ("1", "Gamma Panchayat", "G000003", "gamma.example"),
    ("2", "Alpha Panchayat", "G000001", "alpha.example"),
    ("3", "Beta Panchayat", "G000002", "beta.example"),
]


def _config(total: int = 3) -> SiteConfig:
    validation = dataclasses.replace(
        CONFIG.validation, expected_total_rows=total, expected_prefix_counts=(("G", total),)
    )
    return dataclasses.replace(CONFIG, validation=validation)


def _html(rows: list[Row]) -> str:
    body = "".join(
        f'<tr><td>{s}</td><td>{n}</td><td>{c}</td><td><a href="http://{w}/">{w}</a></td></tr>'
        for s, n, c, w in rows
    )
    head = "<tr><th>Slno</th><th>Localbody Name</th><th>Localbody Code</th><th>Website</th></tr>"
    return (
        '<html><body><table class="responsive-enabled">'
        f"<thead>{head}</thead><tbody>{body}</tbody></table></body></html>"
    )


def _pages(tmp_path: Path, *page_rows: list[Row], url: bool = True) -> list[RunPage]:
    pages: list[RunPage] = []
    for number, rows in enumerate(page_rows, start=1):
        saved = tmp_path / "cache" / f"page_{number - 1:03d}.html"
        address = f"https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C{number - 1}"
        pages.append(RunPage(number, address if url else "", saved, _html(rows)))
    return pages


class Recorder:
    """Keeps the status text of every snapshot it receives."""

    def __init__(self) -> None:
        self.statuses: list[str] = []

    def report(self, snapshot: ProgressSnapshot) -> None:
        if not self.statuses or self.statuses[-1] != snapshot.status_text:
            self.statuses.append(snapshot.status_text)


def _run(
    tmp_path: Path, pages: list[RunPage], config: SiteConfig | None = None, when: str = TIME
) -> tuple[RunResult, ProgressSnapshot]:
    snapshot = ProgressSnapshot()
    result = check_and_write(
        config or _config(), pages, tmp_path / "output", when, snapshot, Recorder()
    )
    return result, snapshot


def test_first_run_writes_sorted_csv_and_initial_ledger_line(tmp_path: Path) -> None:
    snapshot = ProgressSnapshot()
    result = check_and_write(
        _config(),
        _pages(tmp_path, ROWS[:2], ROWS[2:]),
        tmp_path / "output",
        TIME,
        snapshot,
        Recorder(),
    )
    csv_path = tmp_path / "output" / "localbody_codes_and_names.csv"
    assert result.succeeded
    assert result.csv_path == csv_path
    assert result.message == f"Saved 3 rows to {csv_path}. Ledger: first run."
    assert result.validation is not None and result.validation.passed
    assert read_csv(csv_path, "utf-8-sig") == [
        {
            "Slno": "1",
            "Localbody Name": "Alpha Panchayat",
            "Localbody Code": "G000001",
            "Website": "https://alpha.example/",
        },
        {
            "Slno": "2",
            "Localbody Name": "Beta Panchayat",
            "Localbody Code": "G000002",
            "Website": "https://beta.example/",
        },
        {
            "Slno": "3",
            "Localbody Name": "Gamma Panchayat",
            "Localbody Code": "G000003",
            "Website": "https://gamma.example/",
        },
    ]
    ledger = read_csv(tmp_path / "output" / "localbody_codes_and_names_ledger.csv", "utf-8-sig")
    assert ledger == [
        {
            "run_timestamp": TIME,
            "change_type": "initial_load",
            "localbody_code": "",
            "field": "",
            "old_value": "",
            "new_value": "3",
        },
    ]
    assert [entry.change_type for entry in result.ledger_entries] == ["initial_load"]
    assert snapshot.rows_collected == 3
    assert [record["Localbody Code"] for record in snapshot.records] == [
        "G000001",
        "G000002",
        "G000003",
    ]
    assert snapshot.expected_total_rows == 3
    assert snapshot.prefix_counts_expected == {"G": 3}
    assert snapshot.prefix_counts_found == {"G": 3}


def test_progress_texts_in_order(tmp_path: Path) -> None:
    recorder = Recorder()
    check_and_write(
        _config(), _pages(tmp_path, ROWS), tmp_path / "output", TIME, ProgressSnapshot(), recorder
    )
    assert recorder.statuses == ["Reading tables", "Checking counts", "Saving"]


def test_second_run_with_same_data_records_no_changes(tmp_path: Path) -> None:
    _run(tmp_path, _pages(tmp_path, ROWS))
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS), when=LATER)
    assert result.succeeded
    assert result.message.endswith("Ledger: no changes.")
    ledger = read_csv(tmp_path / "output" / "localbody_codes_and_names_ledger.csv", "utf-8-sig")
    assert [line["change_type"] for line in ledger] == ["initial_load", "no_changes"]
    assert ledger[1]["run_timestamp"] == LATER


def test_ledger_summary_counts_added_removed_and_changed(tmp_path: Path) -> None:
    _run(tmp_path, _pages(tmp_path, ROWS))
    new_rows: list[Row] = [
        ("1", "Alpha Grama Panchayat", "G000001", "alpha.example"),
        ("2", "Beta Panchayat", "G000002", "beta.example"),
        ("3", "Delta Panchayat", "G000004", "delta.example"),
    ]
    result, _ = _run(tmp_path, _pages(tmp_path, new_rows), when=LATER)
    assert result.message.endswith("Ledger: 1 added, 1 removed, 1 changed.")


def test_failed_check_writes_nothing(tmp_path: Path) -> None:
    result, snapshot = _run(tmp_path, _pages(tmp_path, ROWS), config=_config(total=4))
    assert not result.succeeded
    assert result.message == "Checks failed: Total rows, Count G. Nothing was written."
    assert result.csv_path is None
    assert result.ledger_entries == ()
    assert result.validation is not None
    assert not (tmp_path / "output").exists()
    assert snapshot.rows_collected == 3
    assert snapshot.prefix_counts_found == {"G": 3}


def test_empty_page_is_named_with_its_url_and_saved_file(tmp_path: Path) -> None:
    pages = _pages(tmp_path, ROWS, [])
    result, _ = _run(tmp_path, pages)
    lines = result.message.splitlines()
    assert lines[0] == "Checks failed: Pages with rows. Nothing was written."
    assert lines[1:] == [f"Page 2: {pages[1].url} (saved as {pages[1].saved_path})"]


def test_saved_run_pages_without_url_name_the_file_only(tmp_path: Path) -> None:
    pages = _pages(tmp_path, ROWS, [], url=False)
    result, _ = _run(tmp_path, pages)
    assert result.message.splitlines()[1:] == [f"Page 2: saved as {pages[1].saved_path}"]


def test_page_without_the_table_fails_before_checking(tmp_path: Path) -> None:
    pages = _pages(tmp_path, ROWS)
    broken = dataclasses.replace(pages[0], html="<html><body>No table</body></html>")
    result, _ = _run(tmp_path, [broken])
    assert not result.succeeded
    assert result.message.startswith("Page 1 could not be read:")
    assert str(broken.saved_path) in result.message
    assert result.validation is None
    assert not (tmp_path / "output").exists()


def test_previous_csv_in_wrong_shape_writes_nothing(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    csv_path = output / "localbody_codes_and_names.csv"
    csv_path.write_bytes(b"a,b\r\n1\r\n")
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
    assert not result.succeeded
    assert result.message.startswith("Saving failed, nothing was written:")
    assert csv_path.read_bytes() == b"a,b\r\n1\r\n"
    assert not (output / "localbody_codes_and_names_ledger.csv").exists()


def test_ledger_that_cannot_be_appended_is_reported(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    ledger_path = output / "localbody_codes_and_names_ledger.csv"
    ledger_path.write_bytes(b"other,header\r\n")
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
    csv_path = output / "localbody_codes_and_names.csv"
    assert not result.succeeded
    assert result.message.startswith(
        f"The CSV was written to {csv_path}, but the ledger was not updated:"
    )
    assert result.csv_path == csv_path
    assert ledger_path.read_bytes() == b"other,header\r\n"


def test_previous_csv_that_is_not_valid_text_writes_nothing(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    csv_path = output / "localbody_codes_and_names.csv"
    csv_path.write_bytes(b"\xff\xfe not text\r\n")
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
    assert not result.succeeded
    assert result.message.startswith(
        f"Saving failed, nothing was written: {csv_path} is not valid utf-8-sig text:"
    )
    assert result.csv_path is None
    assert csv_path.read_bytes() == b"\xff\xfe not text\r\n"
    assert not (output / "localbody_codes_and_names_ledger.csv").exists()


def test_ledger_that_is_not_valid_text_is_reported(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    ledger_path = output / "localbody_codes_and_names_ledger.csv"
    ledger_path.write_bytes(b"\xff\xfe not text\r\n")
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
    csv_path = output / "localbody_codes_and_names.csv"
    assert not result.succeeded
    assert result.message.startswith(
        f"The CSV was written to {csv_path}, but the ledger was not updated: "
        f"{ledger_path} is not valid utf-8-sig text:"
    )
    assert result.csv_path == csv_path
    assert ledger_path.read_bytes() == b"\xff\xfe not text\r\n"
