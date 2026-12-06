"""Turn the data table of one HTML page into headers and rows of text."""

from dataclasses import dataclass


class TableNotFoundError(Exception):
    """The page has no table that matches the table selector."""


@dataclass(frozen=True, slots=True)
class ParsedTable:
    """The text of one HTML table.

    Attributes:
        headers: The header cell texts, in order.
        rows: One tuple of cell texts per data row, in page order.
    """

    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


def parse_table(html: str, table_selector: str) -> ParsedTable:
    """Find the table matching ``table_selector`` and return its text.

    Uses BeautifulSoup with Python's built-in ``html.parser`` (not ``lxml``).
    A cell's text is its visible text with leading and trailing whitespace
    removed; whitespace inside the text is kept (spec C-01). For a link cell
    this is the link's visible text, not its href.

    Args:
        html: The full HTML of one page.
        table_selector: CSS selector that matches the data table.

    Returns:
        The table's headers and rows.

    Raises:
        TableNotFoundError: If no table matches ``table_selector``.
    """
    raise NotImplementedError("Sprint 1: Engineer B")
