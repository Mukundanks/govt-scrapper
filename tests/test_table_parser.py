"""Tests for turning a page's data table into headers and rows."""

from pathlib import Path

import pytest

from lsg_scraper.parsing.table_parser import (
    TableNotFoundError,
    TableShapeError,
    parse_table,
)

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "lsgkerala_websites"
SELECTOR = "table.responsive-enabled"
HEADERS = ("Slno", "Localbody Name", "Localbody Code", "Website")


def _fixture(file_name: str) -> str:
    return (FIXTURES_DIR / file_name).read_text(encoding="utf-8")


def _page(body_rows: str, head: str = "<tr><th>A</th><th>B</th></tr>") -> str:
    """Build a small page with one data table and one layout table."""
    return (
        "<html><body><table><tr><td>layout</td></tr></table>"
        f'<table class="data"><thead>{head}</thead><tbody>{body_rows}</tbody></table>'
        "</body></html>"
    )


def test_page_000_headers_and_rows() -> None:
    table = parse_table(_fixture("page_000.html"), SELECTOR)
    assert table.headers == HEADERS
    assert len(table.rows) == 20
    assert table.rows[0] == (
        "1",
        "Adat Grama Panchayat",
        "G080601",
        "adatpanchayat.lsgkerala.gov.in",
    )
    assert table.rows[19][0] == "20"


def test_page_059_serial_numbers() -> None:
    table = parse_table(_fixture("page_059.html"), SELECTOR)
    assert table.headers == HEADERS
    assert [row[0] for row in table.rows] == [str(number) for number in range(1181, 1201)]


def test_link_cell_gives_visible_text_not_href() -> None:
    html = _page('<tr><td>1</td><td><a href="http://x.example/">x.example</a></td></tr>')
    assert parse_table(html, "table.data").rows == (("1", "x.example"),)


def test_whitespace_inside_a_cell_becomes_one_space() -> None:
    html = _page("<tr><td>\n  Adat  Grama\tPanchayat \n</td><td> 2 </td></tr>")
    assert parse_table(html, "table.data").rows == (("Adat Grama Panchayat", "2"),)


def test_line_breaks_inside_names_become_one_space() -> None:
    # As on the live site (Issue #19): the HTML of these names holds a line break.
    html = _page(
        "<tr><td>Kalikavu\r\n Block Panchayat</td><td>Thrikkakara\n Municipality</td></tr>"
    )
    assert parse_table(html, "table.data").rows == (
        ("Kalikavu Block Panchayat", "Thrikkakara Municipality"),
    )


def test_non_breaking_spaces_become_plain_spaces() -> None:
    html = _page("<tr><td>Adat&nbsp;Grama\u00a0Panchayat</td><td>&nbsp;2&nbsp;</td></tr>")
    assert parse_table(html, "table.data").rows == (("Adat Grama Panchayat", "2"),)


def test_header_whitespace_becomes_one_space() -> None:
    head = "<tr><th>Localbody\r\n  Name</th><th> B </th></tr>"
    assert parse_table(_page("", head), "table.data").headers == ("Localbody Name", "B")


def test_non_ascii_text_is_kept() -> None:
    html = _page("<tr><td>അടാട്ട്</td><td>G080601</td></tr>")
    assert parse_table(html, "table.data").rows == (("അടാട്ട്", "G080601"),)


def test_no_matching_table_raises() -> None:
    with pytest.raises(TableNotFoundError):
        parse_table(_fixture("page_000.html"), "table.missing")


def test_more_than_one_matching_table_raises() -> None:
    # The sample page has 4 tables: 3 for layout and 1 for data.
    with pytest.raises(TableNotFoundError) as caught:
        parse_table(_fixture("page_000.html"), "table")
    assert "4" in str(caught.value)


def test_selector_matching_a_non_table_raises() -> None:
    with pytest.raises(TableNotFoundError):
        parse_table(_fixture("page_000.html"), "li.pager__item--next")


@pytest.mark.parametrize(
    "row",
    ["<tr><td>1</td></tr>", "<tr><td>1</td><td>2</td><td>3</td></tr>"],
    ids=["too-few", "too-many"],
)
def test_row_with_wrong_cell_count_raises(row: str) -> None:
    with pytest.raises(TableShapeError):
        parse_table(_page(row), "table.data")


def test_empty_tbody_gives_no_rows() -> None:
    table = parse_table(_page(""), "table.data")
    assert table.headers == ("A", "B")
    assert table.rows == ()


def test_nested_table_rows_are_not_counted() -> None:
    inner = "<table><thead><tr><th>X</th></tr></thead><tbody><tr><td>in</td></tr></tbody></table>"
    html = _page(f"<tr><td>1</td><td>{inner}</td></tr>")
    table = parse_table(html, "table.data")
    assert len(table.rows) == 1
    assert table.rows[0][0] == "1"


def test_table_without_header_row_raises() -> None:
    html = '<table class="data"><tbody><tr><td>1</td></tr></tbody></table>'
    with pytest.raises(TableShapeError):
        parse_table(html, "table.data")
