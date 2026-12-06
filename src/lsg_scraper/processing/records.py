"""Build output records from parsed tables, then sort and renumber them."""

from collections.abc import Sequence

from lsg_scraper.config import ColumnSpec
from lsg_scraper.parsing.table_parser import ParsedTable

# One output row: output column name -> value.
Record = dict[str, str]


def build_records(tables: Sequence[ParsedTable], columns: Sequence[ColumnSpec]) -> list[Record]:
    """Turn the rows of every page into output records, in page order.

    For each ``cell_text`` column, the cell under ``source_header`` is put into
    the column's ``template`` at ``{text}``. The ``row_number`` column is left
    empty here and filled by ``sort_and_renumber``.

    Args:
        tables: The parsed table of every page, in page order.
        columns: The output columns from the settings file.

    Returns:
        One record per data row.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")


def sort_and_renumber(
    records: Sequence[Record], sort_by: str, columns: Sequence[ColumnSpec]
) -> list[Record]:
    """Sort records by one column and number them 1..N in the new order.

    Args:
        records: The records to sort. They are not changed.
        sort_by: The output column to sort by, ascending.
        columns: The output columns; the ``row_number`` column gets 1..N.

    Returns:
        New, sorted and renumbered records.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")
