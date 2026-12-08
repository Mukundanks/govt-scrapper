"""Tests for the hard checks of spec section 5."""

import dataclasses
from pathlib import Path

from lsg_scraper.config import SiteConfig, load_site_config
from lsg_scraper.parsing.table_parser import ParsedTable, parse_table
from lsg_scraper.processing.records import Record, build_records, sort_and_renumber
from lsg_scraper.validation.checks import CheckResult, ValidationReport, run_checks

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "lsgkerala_websites"
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
HEADERS = ("Slno", "Localbody Name", "Localbody Code", "Website")
REAL_NAMES = [
    "Header names",
    "Pages with rows",
    "Serial numbers",
    "Total rows",
    "Count B",
    "Count C",
    "Count D",
    "Count G",
    "Count M",
    "Code pattern",
    "Unique Localbody Code",
    "Required cells",
    "Clean text",
]


def _config(total: int, prefix_counts: dict[str, int]) -> SiteConfig:
    validation = dataclasses.replace(
        CONFIG.validation,
        expected_total_rows=total,
        expected_prefix_counts=tuple(prefix_counts.items()),
    )
    return dataclasses.replace(CONFIG, validation=validation)


# Expected values that fit page 0 of the sample pages (20 rows).
PAGE_0_CONFIG = _config(20, {"B": 2, "C": 0, "D": 1, "G": 16, "M": 1})
# Expected values that fit the small tables made by _table (codes G000001, G000002 ...).
SMALL_CONFIG = _config(3, {"G": 3})


def _page(file_name: str) -> ParsedTable:
    html = (FIXTURES_DIR / file_name).read_text(encoding="utf-8")
    return parse_table(html, CONFIG.table.selector)


def _records(tables: list[ParsedTable]) -> list[Record]:
    built = build_records(tables, CONFIG.columns)
    return sort_and_renumber(built, CONFIG.output.sort_by, CONFIG.columns)


def _table(*serials: str, first_code: int = 1) -> ParsedTable:
    rows = tuple(
        (serial, f"Name {index}", f"G{index:06d}", f"site{index}.example")
        for index, serial in enumerate(serials, start=first_code)
    )
    return ParsedTable(headers=HEADERS, rows=rows)


def _result(report: ValidationReport, name: str) -> CheckResult:
    matches = [result for result in report.results if result.name == name]
    assert len(matches) == 1, f"expected exactly one result named {name!r}"
    return matches[0]


def test_real_page_passes_every_check() -> None:
    tables = [_page("page_000.html")]
    report = run_checks(tables, _records(tables), PAGE_0_CONFIG)
    assert [result.name for result in report.results] == REAL_NAMES
    assert report.passed
    assert all(result.detail == "" for result in report.results)


def test_counts_show_expected_and_found() -> None:
    tables = [_page("page_000.html")]
    report = run_checks(tables, _records(tables), CONFIG)
    assert not report.passed
    assert _result(report, "Total rows") == CheckResult("Total rows", False, "1200", "20", "")
    assert _result(report, "Count G") == CheckResult("Count G", False, "941", "16", "")
    assert _result(report, "Count C") == CheckResult("Count C", False, "6", "0", "")


def test_every_check_runs_even_after_a_failure() -> None:
    tables = [_page("page_000.html"), _page("page_059.html")]
    report = run_checks(tables, _records(tables), CONFIG)
    assert [result.name for result in report.results] == REAL_NAMES
    assert _result(report, "Header names").passed
    assert _result(report, "Code pattern").passed
    assert not _result(report, "Serial numbers").passed


def test_small_tables_pass() -> None:
    tables = [_table("1", "2"), _table("3", first_code=3)]
    report = run_checks(tables, _records(tables), SMALL_CONFIG)
    assert report.passed
    assert _result(report, "Serial numbers") == CheckResult(
        "Serial numbers", True, "1 to 3", "1 to 3", ""
    )


def test_wrong_headers_name_the_page() -> None:
    good = _table("1")
    bad = ParsedTable(("Slno", "Name", "Localbody Code", "Website"), (("2", "N", "G000002", "w"),))
    report = run_checks([good, bad], [], SMALL_CONFIG)
    result = _result(report, "Header names")
    assert not result.passed
    assert result.expected == "Slno, Localbody Name, Localbody Code, Website"
    assert result.found == "Slno, Name, Localbody Code, Website"
    assert result.detail == "Pages with other headers: 2"


def test_empty_page_is_named() -> None:
    report = run_checks([_table("1"), _table(), _table("2")], [], SMALL_CONFIG)
    assert _result(report, "Pages with rows") == CheckResult(
        "Pages with rows", False, "0 empty pages", "1 empty pages", "Empty pages: 2"
    )


def test_missing_and_repeated_serial_numbers() -> None:
    report = run_checks([_table("1", "2"), _table("2")], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert not result.passed
    assert result.expected == "1 to 3"
    assert result.found == "1 missing, 1 repeated, 0 out of range, 0 not a number"
    assert result.detail == "Missing: 3; Repeated: 2"


def test_serial_numbers_out_of_range_or_not_numbers() -> None:
    report = run_checks([_table("1", "7", "x", "٣")], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert result.found == "3 missing, 0 repeated, 1 out of range, 2 not a number"
    assert result.detail == "Missing: 2, 3, 4; Out of range: 7; Not a number: 'x', '٣'"


def test_serial_numbers_of_a_page_without_the_header_count_as_missing() -> None:
    no_serial = ParsedTable(("Localbody Name", "Localbody Code", "Website"), (("N", "G1", "w"),))
    report = run_checks([_table("1"), no_serial], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert not result.passed
    assert result.detail == "Missing: 2"


def test_bad_codes_are_listed() -> None:
    records = [
        {"Slno": "1", "Localbody Name": "a", "Localbody Code": "G000001", "Website": "w"},
        {"Slno": "2", "Localbody Name": "b", "Localbody Code": "X000002", "Website": "w"},
        {"Slno": "3", "Localbody Name": "c", "Localbody Code": "G00003", "Website": "w"},
    ]
    report = run_checks([], records, SMALL_CONFIG)
    result = _result(report, "Code pattern")
    assert not result.passed
    assert result.found == "2 codes that do not match"
    assert result.detail == "Codes that do not match ^[BCDGM][0-9]{6}$: 'X000002', 'G00003'"


def test_code_with_a_trailing_newline_does_not_match() -> None:
    records = [{"Slno": "1", "Localbody Name": "a", "Localbody Code": "G000001\n", "Website": "w"}]
    report = run_checks([], records, SMALL_CONFIG)
    assert not _result(report, "Code pattern").passed


def test_repeated_codes_are_listed() -> None:
    tables = [_table("1", "2", "3")]
    records = _records(tables)
    records[2]["Localbody Code"] = records[0]["Localbody Code"]
    report = run_checks(tables, records, SMALL_CONFIG)
    assert _result(report, "Unique Localbody Code") == CheckResult(
        "Unique Localbody Code",
        False,
        "0 repeated values",
        "1 repeated values",
        "Repeated values: 'G000001'",
    )


def test_empty_required_cells_are_named() -> None:
    table = ParsedTable(
        HEADERS,
        (
            ("1", "Name 1", "G000001", "site1.example"),
            ("2", "", "G000002", ""),
            ("3", "Name 3", "G000003", "site3.example"),
        ),
    )
    report = run_checks([table], _records([table]), SMALL_CONFIG)
    assert _result(report, "Required cells") == CheckResult(
        "Required cells",
        False,
        "0 empty cells",
        "2 empty cells",
        "Empty cells: page 1 row 2 'Localbody Name', page 1 row 2 'Website'",
    )


def test_long_lists_are_shortened() -> None:
    report = run_checks([_table(*[str(n) for n in range(13, 25)])], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert result.detail == (
        "Missing: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 and 2 more; "
        "Out of range: 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 and 2 more"
    )


def test_no_pages_and_no_records() -> None:
    report = run_checks([], [], SMALL_CONFIG)
    assert not report.passed
    assert _result(report, "Total rows").found == "0"
    assert _result(report, "Serial numbers").passed


CLEAN_EXPECTED = "0 values with line breaks, tabs, control characters or extra spaces"


def _record(name: str, code: str = "G000001", website: str = "https://a.example/") -> Record:
    return {"Slno": "1", "Localbody Name": name, "Localbody Code": code, "Website": website}


def test_values_with_line_breaks_or_extra_spaces_are_named() -> None:
    records = [
        _record("Kalikavu\r\n Block Panchayat", code="B100200"),
        _record("Name  2", code="G000002", website="https://b.example/ "),
        _record("Name 3", code="G000003"),
    ]
    report = run_checks([], records, SMALL_CONFIG)
    assert _result(report, "Clean text") == CheckResult(
        "Clean text",
        False,
        CLEAN_EXPECTED,
        "3 values with line breaks, tabs, control characters or extra spaces",
        "Values: 'B100200' 'Localbody Name', 'G000002' 'Localbody Name', 'G000002' 'Website'",
    )


def test_tabs_odd_spaces_and_control_characters_are_not_clean() -> None:
    for bad in ("a\tb", "a\u00a0b", "a\x00b", "a\u2028b", " a", "a\x7f", ""):
        report = run_checks([], [_record(bad)], SMALL_CONFIG)
        assert _result(report, "Clean text").passed is (bad == ""), repr(bad)


def test_clean_values_pass() -> None:
    report = run_checks([], [_record("അടാട്ട് Grama Panchayat")], SMALL_CONFIG)
    assert _result(report, "Clean text") == CheckResult(
        "Clean text", True, CLEAN_EXPECTED, CLEAN_EXPECTED, ""
    )
