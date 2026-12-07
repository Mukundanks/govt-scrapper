"""Tests for working out ledger lines and appending them to the ledger file."""

from pathlib import Path

import pytest

from lsg_scraper.config import load_site_config
from lsg_scraper.output.csv_writer import read_csv
from lsg_scraper.output.ledger import (
    ChangeType,
    LedgerEntry,
    LedgerError,
    append_ledger,
    compute_changes,
)
from lsg_scraper.processing.records import Record

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml").output
TIME = "2026-12-07T14:30:00+05:30"
ENCODING = "utf-8-sig"
HEADER_LINE = "run_timestamp,change_type,localbody_code,field,old_value,new_value"


def _record(code: str, name: str = "Name", website: str = "https://a/") -> Record:
    return {"Slno": "1", "Localbody Name": name, "Localbody Code": code, "Website": website}


def _entry(
    change_type: str, key: str = "", field: str = "", old: str = "", new: str = ""
) -> LedgerEntry:
    return LedgerEntry(TIME, change_type, key, field, old, new)


def test_first_run_is_one_initial_load_line() -> None:
    current = [_record("G000001"), _record("G000002")]
    assert compute_changes(None, current, OUTPUT, TIME) == [_entry("initial_load", new="2")]


def test_same_data_is_one_no_changes_line() -> None:
    records = [_record("G000001"), _record("G000002")]
    changed_serial = [dict(record, Slno="9") for record in records]
    assert compute_changes(records, changed_serial, OUTPUT, TIME) == [_entry("no_changes", new="2")]


def test_added_and_removed_in_key_order() -> None:
    previous = [_record("G000003"), _record("G000001")]
    current = [_record("G000002"), _record("G000001"), _record("B000009")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("added", "B000009"),
        _entry("added", "G000002"),
        _entry("removed", "G000003"),
    ]


def test_changed_code_is_one_removed_and_one_added_line() -> None:
    previous = [_record("M000001", "Town")]
    current = [_record("C000001", "Town")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("added", "C000001"),
        _entry("removed", "M000001"),
    ]


def test_tracked_columns_changes_in_settings_order() -> None:
    previous = [_record("G000001", "Old name", "https://old/"), _record("G000002", "Same")]
    current = [_record("G000001", "New name", "https://new/"), _record("G000002", "Same")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("name_changed", "G000001", "Localbody Name", "Old name", "New name"),
        _entry("website_changed", "G000001", "Website", "https://old/", "https://new/"),
    ]


def test_values_are_compared_exactly() -> None:
    previous = [_record("G000001", "Name")]
    current = [_record("G000001", "Name ")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("name_changed", "G000001", "Localbody Name", "Name", "Name ")
    ]


def test_change_types_are_plain_text() -> None:
    entry = compute_changes(None, [], OUTPUT, TIME)[0]
    assert entry.change_type == ChangeType.INITIAL_LOAD
    assert entry == _entry("initial_load", new="0")


@pytest.mark.parametrize("which", ["previous", "current"])
def test_repeated_key_is_refused(which: str) -> None:
    once = [_record("G000001")]
    twice = [_record("G000001"), _record("G000001", "Other")]
    previous, current = (twice, once) if which == "previous" else (once, twice)
    with pytest.raises(LedgerError) as caught:
        compute_changes(previous, current, OUTPUT, TIME)
    assert "G000001" in str(caught.value)


def test_previous_csv_without_a_tracked_column_is_refused() -> None:
    previous = [{"Slno": "1", "Localbody Name": "N", "Localbody Code": "G000001"}]
    with pytest.raises(LedgerError) as caught:
        compute_changes(previous, [_record("G000001")], OUTPUT, TIME)
    assert "Website" in str(caught.value)


def test_new_ledger_gets_bom_header_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    append_ledger(path, [_entry("initial_load", new="1200")], "localbody_code", ENCODING)
    assert path.read_bytes() == (
        b"\xef\xbb\xbf"
        + HEADER_LINE.encode()
        + b"\r\n"
        + TIME.encode()
        + b",initial_load,,,,1200\r\n"
    )


def test_second_append_adds_lines_only(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    append_ledger(path, [_entry("initial_load", new="2")], "localbody_code", ENCODING)
    append_ledger(
        path,
        [
            _entry("name_changed", "G000001", "Localbody Name", "Old, name", 'New "name"'),
            _entry("removed", "G000002"),
        ],
        "localbody_code",
        ENCODING,
    )
    data = path.read_bytes()
    assert data.count(b"\xef\xbb\xbf") == 1
    assert data.count(HEADER_LINE.encode()) == 1
    rows = read_csv(path, ENCODING)
    assert [row["change_type"] for row in rows] == ["initial_load", "name_changed", "removed"]
    assert rows[1]["old_value"] == "Old, name"
    assert rows[1]["new_value"] == 'New "name"'
    assert [item.name for item in tmp_path.iterdir()] == ["ledger.csv"]


def test_ledger_with_another_header_is_left_unchanged(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    path.write_bytes(b"run_timestamp,change_type,code,field,old_value,new_value\r\n")
    before = path.read_bytes()
    with pytest.raises(LedgerError):
        append_ledger(path, [_entry("no_changes", new="1")], "localbody_code", ENCODING)
    assert path.read_bytes() == before


def test_ledger_without_a_final_line_break_is_left_unchanged(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    path.write_bytes((HEADER_LINE + "\r\n" + TIME + ",no_changes,,,,1").encode())
    before = path.read_bytes()
    with pytest.raises(LedgerError):
        append_ledger(path, [_entry("no_changes", new="1")], "localbody_code", ENCODING)
    assert path.read_bytes() == before


def test_no_entries_write_nothing(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    with pytest.raises(LedgerError):
        append_ledger(path, [], "localbody_code", ENCODING)
    assert not path.exists()
