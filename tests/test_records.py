"""Tests for building output records, then sorting and renumbering them."""

from pathlib import Path

import pytest

from lsg_scraper.config import ColumnKind, ColumnSpec, load_site_config
from lsg_scraper.parsing.table_parser import ParsedTable, parse_table
from lsg_scraper.processing.records import (
    Record,
    RecordBuildError,
    build_records,
    sort_and_renumber,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "lsgkerala_websites"
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
COLUMNS = CONFIG.columns
COLUMN_NAMES = ["Slno", "Localbody Name", "Localbody Code", "Website"]
HEADERS = ("Slno", "Localbody Name", "Localbody Code", "Website")


def _page(file_name: str) -> ParsedTable:
    html = (FIXTURES_DIR / file_name).read_text(encoding="utf-8")
    return parse_table(html, CONFIG.table.selector)


def _record(slno: str, name: str, code: str) -> Record:
    return {"Slno": slno, "Localbody Name": name, "Localbody Code": code, "Website": "w"}


def test_first_page_builds_twenty_records() -> None:
    records = build_records([_page("page_000.html")], COLUMNS)
    assert len(records) == 20
    assert records[0] == {
        "Slno": "",
        "Localbody Name": "Adat Grama Panchayat",
        "Localbody Code": "G080601",
        "Website": "https://adatpanchayat.lsgkerala.gov.in/",
    }
    assert list(records[0]) == COLUMN_NAMES


def test_pages_are_kept_in_page_order() -> None:
    first, last = _page("page_000.html"), _page("page_059.html")
    records = build_records([first, last], COLUMNS)
    assert len(records) == 40
    assert records[19]["Localbody Code"] == first.rows[19][2]
    assert records[20]["Localbody Code"] == last.rows[0][2]


def test_columns_are_found_by_header_name_not_position() -> None:
    table = ParsedTable(
        headers=("Website", "Localbody Code", "Slno", "Localbody Name"),
        rows=(("x.example", "G000001", "1", "Some Panchayat"),),
    )
    assert build_records([table], COLUMNS) == [
        {
            "Slno": "",
            "Localbody Name": "Some Panchayat",
            "Localbody Code": "G000001",
            "Website": "https://x.example/",
        }
    ]


def test_cell_text_with_braces_is_kept_as_it_is() -> None:
    table = ParsedTable(headers=HEADERS, rows=(("1", "Name {x}", "G000001", "a{b}c"),))
    record = build_records([table], COLUMNS)[0]
    assert record["Localbody Name"] == "Name {x}"
    assert record["Website"] == "https://a{b}c/"


def test_missing_source_column_is_refused() -> None:
    good = ParsedTable(headers=HEADERS, rows=())
    bad = ParsedTable(headers=("Slno", "Localbody Name", "Website"), rows=())
    with pytest.raises(RecordBuildError) as caught:
        build_records([good, bad], COLUMNS)
    assert "Localbody Code" in str(caught.value)
    assert "2" in str(caught.value)


def test_no_tables_give_no_records() -> None:
    assert build_records([], COLUMNS) == []


def test_sort_and_renumber() -> None:
    records = [_record("", "Gamma", "G000002"), _record("", "Beta", "B000001")]
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    assert result == [_record("1", "Beta", "B000001"), _record("2", "Gamma", "G000002")]


def test_input_records_are_not_changed() -> None:
    records = [_record("", "Gamma", "G000002"), _record("", "Beta", "B000001")]
    before = [dict(record) for record in records]
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    assert records == before
    assert all(new is not old for new in result for old in records)


def test_equal_sort_values_keep_their_order() -> None:
    records = [_record("", "First", "G000001"), _record("", "Second", "G000001")]
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    assert [record["Localbody Name"] for record in result] == ["First", "Second"]


def test_real_pages_sort_by_code_with_new_serial_numbers() -> None:
    records = build_records([_page("page_000.html"), _page("page_059.html")], COLUMNS)
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    codes = [record["Localbody Code"] for record in result]
    assert codes == sorted(codes)
    assert [record["Slno"] for record in result] == [str(number) for number in range(1, 41)]


def test_row_number_column_can_be_anywhere() -> None:
    columns = (
        ColumnSpec("Code", ColumnKind.CELL_TEXT, "Localbody Code", "{text}"),
        ColumnSpec("No", ColumnKind.ROW_NUMBER, None, None),
    )
    table = ParsedTable(
        headers=HEADERS, rows=(("1", "n", "M000002", "w"), ("2", "n", "C000001", "w"))
    )
    records = build_records([table], columns)
    assert sort_and_renumber(records, "Code", columns) == [
        {"Code": "C000001", "No": "1"},
        {"Code": "M000002", "No": "2"},
    ]


def test_no_records_sort_to_no_records() -> None:
    assert sort_and_renumber([], "Localbody Code", COLUMNS) == []
