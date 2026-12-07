"""Turn the data table of one HTML page into headers and rows of text."""

from dataclasses import dataclass

from bs4 import BeautifulSoup, Tag


class TableNotFoundError(Exception):
    """The page does not have exactly one table that matches the table selector."""


class TableShapeError(Exception):
    """The table has no header row, or a data row does not match the header."""


@dataclass(frozen=True, slots=True)
class ParsedTable:
    """The text of one HTML table.

    Attributes:
        headers: The header cell texts, in order.
        rows: One tuple of cell texts per data row, in page order.
    """

    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


def _cell_text(cell: Tag) -> str:
    """Return a cell's visible text with leading and trailing whitespace removed.

    For a link this is the link's visible text, not its href. Whitespace
    inside the text is kept as it is (spec C-01).

    Args:
        cell: A ``<th>`` or ``<td>`` element.

    Returns:
        The cell's text.
    """
    return cell.get_text().strip()


def parse_table(html: str, table_selector: str) -> ParsedTable:
    """Find the table matching ``table_selector`` and return its text.

    Uses BeautifulSoup with Python's built-in ``html.parser`` (not ``lxml``).
    The selector must match exactly one element, and it must be a ``<table>``.
    The headers are the ``<th>`` cells of the first ``<thead>`` row. Each
    ``<tbody>`` row gives one data row from its ``<td>`` cells, in page order,
    and must have as many cells as there are headers. Rows of a table nested
    inside a cell are not counted. An empty ``<tbody>`` gives no rows.

    A cell's text is its visible text with leading and trailing whitespace
    removed; whitespace inside the text is kept (spec C-01). For a link cell
    this is the link's visible text, not its href.

    Args:
        html: The full HTML of one page.
        table_selector: CSS selector that matches the data table.

    Returns:
        The table's headers and rows.

    Raises:
        TableNotFoundError: If not exactly one element matches ``table_selector``,
            or the match is not a ``<table>``.
        TableShapeError: If the table has no header row, or a data row has a
            different number of cells than the header row.
    """
    soup = BeautifulSoup(html, "html.parser")

    # More than one match is an error too: picking one of them would be a guess.
    matches = soup.select(table_selector)
    if len(matches) != 1:
        raise TableNotFoundError(
            f"Selector {table_selector!r} matched {len(matches)} elements; expected exactly 1."
        )
    table = matches[0]
    if table.name != "table":
        raise TableNotFoundError(
            f"Selector {table_selector!r} matched a <{table.name}> element, not a <table>."
        )

    # ":scope >" means "direct child of this table", so the rows and cells of a
    # table nested inside a cell are never picked up.
    header_rows = table.select(":scope > thead > tr")
    if not header_rows:
        raise TableShapeError(f"The table matched by {table_selector!r} has no header row.")
    headers = tuple(_cell_text(cell) for cell in header_rows[0].select(":scope > th"))

    rows: list[tuple[str, ...]] = []
    for row_number, row in enumerate(table.select(":scope > tbody > tr"), start=1):
        values = tuple(_cell_text(cell) for cell in row.select(":scope > td"))
        if len(values) != len(headers):
            raise TableShapeError(
                f"Data row {row_number} has {len(values)} cells, "
                f"but the header row has {len(headers)}."
            )
        rows.append(values)

    return ParsedTable(headers=headers, rows=tuple(rows))
