"""Run the checks of spec section 5 on the collected data.

Every check runs, even after another one failed, and gives one
``CheckResult`` with its expected and found values as text. Nothing here
raises for bad data: a failed check is simply a result with ``passed=False``.
Pages are named by number, counted from 1, because this module does not know
page URLs; the pipeline turns a page number into its URL and saved HTML path.
"""

import re
import unicodedata
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from lsg_scraper.config import SiteConfig
from lsg_scraper.parsing.table_parser import ParsedTable
from lsg_scraper.processing.records import Record

# A list in a detail text shows at most this many items, then "and <k> more".
MAX_LISTED_ITEMS = 10

# A serial number is plain ASCII digits only. str.isdigit is not used because
# it also accepts digits of other scripts, such as the Arabic-Indic digits.
_SERIAL_NUMBER = re.compile(r"[0-9]+")


@dataclass(frozen=True, slots=True)
class CheckResult:
    """The outcome of one check.

    Attributes:
        name: Short name of the check, shown in the UI.
        passed: True if the check passed.
        expected: What was expected, as text.
        found: What was found, as text.
        detail: Extra help when the check failed, for example the numbers of
            the pages at fault or the repeated values. Empty when it passed.
    """

    name: str
    passed: bool
    expected: str
    found: str
    detail: str


@dataclass(frozen=True, slots=True)
class ValidationReport:
    """The outcome of every check of one run.

    Attributes:
        results: One result per check, in the order they ran.
    """

    results: tuple[CheckResult, ...]

    @property
    def passed(self) -> bool:
        """True only if every check passed."""
        return all(result.passed for result in self.results)


def _join_items(items: Sequence[str]) -> str:
    """Join items with ", ", showing at most ``MAX_LISTED_ITEMS`` of them.

    Args:
        items: The items to list, already as text.

    Returns:
        For example ``"1, 2, 3"``, or for a list of 12 items
        ``"1, 2, 3, 4, 5, 6, 7, 8, 9, 10 and 2 more"``.
    """
    shown = ", ".join(items[:MAX_LISTED_ITEMS])
    hidden_count = len(items) - MAX_LISTED_ITEMS
    if hidden_count > 0:
        return f"{shown} and {hidden_count} more"
    return shown


def _page_numbers(page_indexes: Sequence[int]) -> str:
    """Turn 0-based page indexes into a list of page numbers counted from 1.

    Args:
        page_indexes: Positions of pages in the ``tables`` list.

    Returns:
        The page numbers joined by ``_join_items``.
    """
    return _join_items([str(index + 1) for index in page_indexes])


def _check_header_names(tables: Sequence[ParsedTable], config: SiteConfig) -> CheckResult:
    """Check 1: every page's table has exactly the expected headers.

    Args:
        tables: The parsed table of every page, in page order.
        config: The site settings.

    Returns:
        The result named "Header names".
    """
    expected_headers = config.table.expected_headers
    expected = ", ".join(expected_headers)
    bad_pages = [index for index, table in enumerate(tables) if table.headers != expected_headers]
    if not bad_pages:
        return CheckResult("Header names", True, expected, expected, "")
    first_bad_headers = tables[bad_pages[0]].headers
    return CheckResult(
        "Header names",
        False,
        expected,
        ", ".join(first_bad_headers),
        f"Pages with other headers: {_page_numbers(bad_pages)}",
    )


def _check_pages_with_rows(tables: Sequence[ParsedTable]) -> CheckResult:
    """Check 2: no page has 0 data rows.

    Args:
        tables: The parsed table of every page, in page order.

    Returns:
        The result named "Pages with rows".
    """
    empty_pages = [index for index, table in enumerate(tables) if not table.rows]
    passed = not empty_pages
    detail = "" if passed else f"Empty pages: {_page_numbers(empty_pages)}"
    return CheckResult(
        "Pages with rows", passed, "0 empty pages", f"{len(empty_pages)} empty pages", detail
    )


def _check_serial_numbers(tables: Sequence[ParsedTable], config: SiteConfig) -> CheckResult:
    """Check 3: the site's own serial numbers are exactly 1 to T.

    T is the number of rows in all tables together. A table without the
    serial header is skipped; check 1 already fails for it, and its rows then
    show up here as missing numbers.

    Args:
        tables: The parsed table of every page, in page order.
        config: The site settings.

    Returns:
        The result named "Serial numbers".
    """
    total_rows = sum(len(table.rows) for table in tables)
    expected = f"1 to {total_rows}"
    serial_header = config.table.source_serial_header

    number_counts: Counter[int] = Counter()
    not_numbers: list[str] = []
    for table in tables:
        if serial_header not in table.headers:
            continue
        column_index = table.headers.index(serial_header)
        for row in table.rows:
            cell = row[column_index]
            if _SERIAL_NUMBER.fullmatch(cell):
                number_counts[int(cell)] += 1
            else:
                not_numbers.append(repr(cell))

    valid_range = range(1, total_rows + 1)
    missing = [number for number in valid_range if number not in number_counts]
    repeated = sorted(number for number, count in number_counts.items() if count > 1)
    out_of_range = sorted(number for number in number_counts if number not in valid_range)

    if not (missing or repeated or out_of_range or not_numbers):
        return CheckResult("Serial numbers", True, expected, expected, "")

    found = (
        f"{len(missing)} missing, {len(repeated)} repeated, "
        f"{len(out_of_range)} out of range, {len(not_numbers)} not a number"
    )
    labelled_lists = [
        ("Missing", [str(number) for number in missing]),
        ("Repeated", [str(number) for number in repeated]),
        ("Out of range", [str(number) for number in out_of_range]),
        ("Not a number", not_numbers),
    ]
    # Only the lists that have items are shown.
    detail = "; ".join(f"{label}: {_join_items(items)}" for label, items in labelled_lists if items)
    return CheckResult("Serial numbers", False, expected, found, detail)


def _check_total_rows(records: Sequence[Record], config: SiteConfig) -> CheckResult:
    """Check 4: the number of records equals ``expected_total_rows``.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        The result named "Total rows".
    """
    expected_total = config.validation.expected_total_rows
    found_total = len(records)
    return CheckResult(
        "Total rows", found_total == expected_total, str(expected_total), str(found_total), ""
    )


def _check_prefix_counts(records: Sequence[Record], config: SiteConfig) -> list[CheckResult]:
    """Check 5: the count of codes per first letter, one result per letter.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        One result named "Count <letter>" per ``expected_prefix_counts`` pair,
        in settings order.
    """
    code_column = config.validation.code_column
    results: list[CheckResult] = []
    for letter, expected_count in config.validation.expected_prefix_counts:
        found_count = sum(1 for record in records if record[code_column].startswith(letter))
        results.append(
            CheckResult(
                f"Count {letter}",
                found_count == expected_count,
                str(expected_count),
                str(found_count),
                "",
            )
        )
    return results


def _check_code_pattern(records: Sequence[Record], config: SiteConfig) -> CheckResult:
    """Check 6: every code fully matches ``code_pattern``.

    ``re.fullmatch`` is used because with ``re.match`` a ``$`` in the pattern
    would still accept a code that ends in a newline.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        The result named "Code pattern".
    """
    pattern = config.validation.code_pattern
    code_column = config.validation.code_column
    bad_codes = [
        record[code_column] for record in records if not re.fullmatch(pattern, record[code_column])
    ]
    passed = not bad_codes
    detail = (
        ""
        if passed
        else f"Codes that do not match {pattern}: {_join_items([repr(code) for code in bad_codes])}"
    )
    return CheckResult(
        "Code pattern",
        passed,
        "0 codes that do not match",
        f"{len(bad_codes)} codes that do not match",
        detail,
    )


def _check_unique_columns(records: Sequence[Record], config: SiteConfig) -> list[CheckResult]:
    """Check 7: no value appears in more than one record, one result per column.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        One result named "Unique <column>" per ``unique_columns`` name, in
        settings order.
    """
    results: list[CheckResult] = []
    for column in config.validation.unique_columns:
        # Counter keeps the order in which values were first seen.
        value_counts = Counter(record[column] for record in records)
        repeated_values = [value for value, count in value_counts.items() if count > 1]
        passed = not repeated_values
        detail = (
            ""
            if passed
            else f"Repeated values: {_join_items([repr(value) for value in repeated_values])}"
        )
        results.append(
            CheckResult(
                f"Unique {column}",
                passed,
                "0 repeated values",
                f"{len(repeated_values)} repeated values",
                detail,
            )
        )
    return results


def _check_required_cells(tables: Sequence[ParsedTable], config: SiteConfig) -> CheckResult:
    """Check 8: no cell under a ``required_non_empty_headers`` header is empty.

    The tables are read, not the records, because an output template such as
    ``https://{text}/`` would turn an empty cell into a non-empty value. A page
    without one of the headers is skipped for it; check 1 already fails for it.

    Args:
        tables: The parsed table of every page, in page order.
        config: The site settings.

    Returns:
        The result named "Required cells".
    """
    required_headers = config.validation.required_non_empty_headers
    empty_cells: list[str] = []
    for page_index, table in enumerate(tables):
        column_indexes = {
            header: table.headers.index(header)
            for header in required_headers
            if header in table.headers
        }
        for row_index, row in enumerate(table.rows):
            for header, column_index in column_indexes.items():
                if row[column_index] == "":
                    empty_cells.append(f"page {page_index + 1} row {row_index + 1} {header!r}")
    passed = not empty_cells
    detail = "" if passed else f"Empty cells: {_join_items(empty_cells)}"
    return CheckResult(
        "Required cells", passed, "0 empty cells", f"{len(empty_cells)} empty cells", detail
    )


def _is_clean_text(value: str) -> bool:
    """Tell whether a value has only single spaces and no control characters.

    Args:
        value: One value of a record.

    Returns:
        False if the value has a line break, a tab, a non-breaking space or
        any other kind of whitespace than one space between words, a space at
        either end, or a control character; True otherwise.
    """
    # str.split() splits on every kind of whitespace, so this is True only
    # when the words are separated by single plain spaces.
    if value != " ".join(value.split()):
        return False
    # Control characters that are not whitespace, such as NUL or DEL.
    return not any(unicodedata.category(character) == "Cc" for character in value)


def _check_clean_text(records: Sequence[Record], config: SiteConfig) -> CheckResult:
    """Check 9: no value has a line break, tab, other control character or extra spaces.

    Added by client decision O-45 after the first live run, where 13 names
    held a line break from the site's HTML.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        The result named "Clean text". A failed value is named by its
        record's code and its column.
    """
    code_column = config.validation.code_column
    bad_values = [
        f"{record[code_column]!r} {column!r}"
        for record in records
        for column, value in record.items()
        if not _is_clean_text(value)
    ]
    passed = not bad_values
    detail = "" if passed else f"Values: {_join_items(bad_values)}"
    what = "values with line breaks, tabs, control characters or extra spaces"
    return CheckResult("Clean text", passed, f"0 {what}", f"{len(bad_values)} {what}", detail)


def run_checks(
    tables: Sequence[ParsedTable], records: Sequence[Record], config: SiteConfig
) -> ValidationReport:
    """Run every check of spec section 5 and report each result.

    Every check runs, even after a failure. The checks, in result order, with
    expected values taken from the settings file:

    1. "Header names": every page's table has exactly the expected headers.
    2. "Pages with rows": no page has 0 data rows.
    3. "Serial numbers": the site's own serial numbers are exactly 1 to T,
       where T is the number of rows in all tables together.
    4. "Total rows": the number of records equals ``expected_total_rows``.
    5. "Count <letter>": one result per ``expected_prefix_counts`` pair.
    6. "Code pattern": every code fully matches ``code_pattern``.
    7. "Unique <column>": one result per ``unique_columns`` name.
    8. "Required cells": no ``required_non_empty_headers`` cell is empty.
    9. "Clean text": no value has a line break, tab, other control character
       or extra spaces (client decision O-45).

    Checks 1 to 3 and 8 read the tables; checks 4 to 7 and 9 read the records.
    A failed check's detail names pages by number, counted from 1, and lists
    what is wrong (at most ``MAX_LISTED_ITEMS`` items per list).

    Args:
        tables: The parsed table of every page, in page order.
        records: The output records built from those tables.
        config: The site settings.

    Returns:
        The report with one result per check, in the order above. Its
        ``passed`` is true only if every check passed.
    """
    results = [
        _check_header_names(tables, config),
        _check_pages_with_rows(tables),
        _check_serial_numbers(tables, config),
        _check_total_rows(records, config),
        *_check_prefix_counts(records, config),
        _check_code_pattern(records, config),
        *_check_unique_columns(records, config),
        _check_required_cells(tables, config),
        _check_clean_text(records, config),
    ]
    return ValidationReport(results=tuple(results))
