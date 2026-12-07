"""Build output records from parsed tables, then sort and renumber them."""

from collections.abc import Sequence

from lsg_scraper.config import ColumnKind, ColumnSpec
from lsg_scraper.parsing.table_parser import ParsedTable

# One output row: output column name -> value.
Record = dict[str, str]


class RecordBuildError(Exception):
    """A page's table lacks a column that an output column reads."""


def _cell_text_sources(
    table: ParsedTable, columns: Sequence[ColumnSpec], page_number: int
) -> dict[str, tuple[int, str]]:
    """Find where each ``cell_text`` column reads its value on one page.

    Columns are found by header name, not by position, so a page whose
    columns are in a different order still gives the right values.

    Args:
        table: The parsed table of one page.
        columns: The output columns from the settings file.
        page_number: The page's number, counted from 1, for error messages.

    Returns:
        For each ``cell_text`` column name: the index of its source header in
        ``table.headers``, and the column's template.

    Raises:
        RecordBuildError: If a ``cell_text`` column has no source header or no
            template, or its source header is not in the table's headers.
    """
    sources: dict[str, tuple[int, str]] = {}
    for column in columns:
        if column.kind is not ColumnKind.CELL_TEXT:
            continue
        # The settings loader already refuses these None cases. This check
        # stands in for an assert, which is not allowed outside tests.
        if column.source_header is None:
            raise RecordBuildError(
                f"Page {page_number}: output column {column.name!r} has no source header."
            )
        if column.template is None:
            raise RecordBuildError(
                f"Page {page_number}: output column {column.name!r} has no template."
            )
        if column.source_header not in table.headers:
            raise RecordBuildError(
                f"Page {page_number} has no {column.source_header!r} column, "
                f"which output column {column.name!r} reads."
            )
        sources[column.name] = (table.headers.index(column.source_header), column.template)
    return sources


def build_records(tables: Sequence[ParsedTable], columns: Sequence[ColumnSpec]) -> list[Record]:
    """Turn the rows of every page into output records, in page order.

    Pages are numbered from 1. On every page, each ``cell_text`` column's
    source column is found by header name before any row is read, even when
    the page has no rows. The cell under that header is put into the
    column's ``template`` at ``{text}``. The cell text is passed as a value,
    so braces inside it are kept as they are. The ``row_number`` column is
    left empty here and filled by ``sort_and_renumber``.

    Each record's keys follow the order of ``columns``.

    Args:
        tables: The parsed table of every page, in page order.
        columns: The output columns from the settings file.

    Returns:
        One record per data row, in page order, then row order. No tables
        give an empty list.

    Raises:
        RecordBuildError: If a page's table lacks the source header of a
            ``cell_text`` column, or such a column has no source header or
            no template. The message names the page number.
    """
    records: list[Record] = []
    for page_number, table in enumerate(tables, start=1):
        sources = _cell_text_sources(table, columns, page_number)
        for row in table.rows:
            record: Record = {}
            for column in columns:
                if column.kind is ColumnKind.CELL_TEXT:
                    source_index, template = sources[column.name]
                    record[column.name] = template.format(text=row[source_index])
                else:
                    # A row_number column: filled in after sorting.
                    record[column.name] = ""
            records.append(record)
    return records


def sort_and_renumber(
    records: Sequence[Record], sort_by: str, columns: Sequence[ColumnSpec]
) -> list[Record]:
    """Sort records by one column and number them 1..N in the new order.

    Sorting is plain text order of ``record[sort_by]``, ascending. Python's
    ``sorted`` is stable, so records with equal values keep their order.
    Every ``row_number`` column gets ``"1"``, ``"2"``, ... in the sorted order.
    Each returned record is a new dict; the input is not changed.

    Args:
        records: The records to sort. They are not changed.
        sort_by: The output column to sort by, ascending.
        columns: The output columns; each ``row_number`` column gets 1..N.

    Returns:
        New, sorted and renumbered records. No records give an empty list.
    """
    row_number_names = [column.name for column in columns if column.kind is ColumnKind.ROW_NUMBER]
    sorted_records = sorted(records, key=lambda record: record[sort_by])
    result: list[Record] = []
    for number, record in enumerate(sorted_records, start=1):
        # A copy, so the caller's records stay as they were.
        new_record = dict(record)
        for name in row_number_names:
            new_record[name] = str(number)
        result.append(new_record)
    return result
