"""Run the checks of spec section 5 on the collected data."""

from collections.abc import Sequence
from dataclasses import dataclass

from lsg_scraper.config import SiteConfig
from lsg_scraper.parsing.table_parser import ParsedTable
from lsg_scraper.processing.records import Record


@dataclass(frozen=True, slots=True)
class CheckResult:
    """The outcome of one check.

    Attributes:
        name: Short name of the check, shown in the UI.
        passed: True if the check passed.
        expected: What was expected, as text.
        found: What was found, as text.
        detail: Extra help when the check failed (for example a page URL).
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


def run_checks(
    tables: Sequence[ParsedTable], records: Sequence[Record], config: SiteConfig
) -> ValidationReport:
    """Run every check of spec section 5 and report each result.

    The checks, with expected values taken from the settings file:

    1. Every page's table has exactly the expected header names.
    2. No page has 0 data rows.
    3. The site's own serial numbers run 1..N with none missing or repeated.
    4. The total number of rows equals ``expected_total_rows``.
    5. The count per first letter of the code equals ``expected_prefix_counts``.
    6. Every code fully matches ``code_pattern``.
    7. Every value in each ``unique_columns`` column is unique.
    8. No ``required_non_empty_headers`` cell is empty.

    Args:
        tables: The parsed table of every page, in page order.
        records: The output records built from those tables.
        config: The site settings.

    Returns:
        The report with one result per check.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")
