"""The check step of a run: read every page's table, check it, and save.

The download step hands over a list of ``RunPage``. This step parses each
page's table, builds, sorts and renumbers the records, runs every check of
spec section 5, and only if all of them pass writes the CSV and appends the
ledger (spec rule: "do not write wrong data").

Nothing here raises for bad data. Every problem becomes a failed
``RunResult`` whose message says what went wrong and, where it helps, which
page (its URL and its saved HTML file).
"""

from collections.abc import Sequence
from pathlib import Path

from lsg_scraper.config import SiteConfig
from lsg_scraper.output.csv_writer import CsvFormatError, read_csv, write_csv_atomically
from lsg_scraper.output.ledger import (
    ChangeType,
    LedgerEntry,
    LedgerError,
    append_ledger,
    compute_changes,
)
from lsg_scraper.parsing.table_parser import (
    ParsedTable,
    TableNotFoundError,
    TableShapeError,
    parse_table,
)
from lsg_scraper.pipeline.progress import ProgressReporter, ProgressSnapshot
from lsg_scraper.pipeline.run_types import RunPage, RunResult
from lsg_scraper.processing.records import (
    Record,
    RecordBuildError,
    build_records,
    sort_and_renumber,
)
from lsg_scraper.validation.checks import ValidationReport, run_checks


def _where(page: RunPage) -> str:
    """Describe where a page came from, for messages.

    Args:
        page: The page to describe.

    Returns:
        The URL and the saved file, or only the saved file when the page has
        no URL (a re-checked saved run).
    """
    if page.url == "":
        return f"saved as {page.saved_path}"
    return f"{page.url} (saved as {page.saved_path})"


def _failed(message: str, validation: ValidationReport | None) -> RunResult:
    """Build the result of a run that wrote nothing.

    Args:
        message: What went wrong, for the user.
        validation: The check results, or None if the checks did not run.

    Returns:
        A failed result with no CSV path and no ledger entries.
    """
    return RunResult(False, message, None, (), validation)


def _prefix_counts_found(records: Sequence[Record], config: SiteConfig) -> dict[str, int]:
    """Count the records whose code starts with each expected letter.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        For each letter of ``expected_prefix_counts``, in settings order, the
        number of records whose code column starts with it.
    """
    code_column = config.validation.code_column
    return {
        letter: sum(1 for record in records if record[code_column].startswith(letter))
        for letter, _ in config.validation.expected_prefix_counts
    }


def _checks_failed_message(
    report: ValidationReport,
    pages: Sequence[RunPage],
    tables: Sequence[ParsedTable],
    config: SiteConfig,
) -> str:
    """Write the message for a run whose checks did not all pass.

    The first line names the failed checks. Then each page that has no rows
    or other headers gets one line with its URL and saved file, so the user
    can open the saved HTML to see what went wrong (spec check 2).

    Args:
        report: The check results.
        pages: The pages of the run, in order.
        tables: The parsed table of each page, in the same order.
        config: The site settings.

    Returns:
        The message, one line per item.
    """
    failed_names = ", ".join(result.name for result in report.results if not result.passed)
    lines = [f"Checks failed: {failed_names}. Nothing was written."]
    expected_headers = config.table.expected_headers
    for page, table in zip(pages, tables, strict=True):
        if not table.rows or table.headers != expected_headers:
            lines.append(f"Page {page.number}: {_where(page)}")
    return "\n".join(lines)


def _ledger_summary(entries: Sequence[LedgerEntry]) -> str:
    """Summarise the ledger lines of a run in a few words.

    Args:
        entries: The ledger lines appended by this run.

    Returns:
        "first run", "no changes", or for example "1 added, 0 removed, 2 changed".
    """
    if len(entries) == 1 and entries[0].change_type == ChangeType.INITIAL_LOAD:
        return "first run"
    if len(entries) == 1 and entries[0].change_type == ChangeType.NO_CHANGES:
        return "no changes"
    added = sum(1 for entry in entries if entry.change_type == ChangeType.ADDED)
    removed = sum(1 for entry in entries if entry.change_type == ChangeType.REMOVED)
    # Every other line is a column change, such as name_changed.
    changed = len(entries) - added - removed
    return f"{added} added, {removed} removed, {changed} changed"


def check_and_write(
    config: SiteConfig,
    pages: Sequence[RunPage],
    output_directory: Path,
    run_timestamp: str,
    snapshot: ProgressSnapshot,
    reporter: ProgressReporter,
) -> RunResult:
    """Read every page's table, run every check, and save only if all pass.

    Steps, each shown in ``snapshot.status_text`` and reported:

    1. "Reading tables": parse each page's table, in order.
    2. Build the records, then sort and renumber them.
    3. "Checking counts": show the row and letter counts, then run every check.
    4. "Saving": write the CSV (atomically), then append the ledger.

    The CSV and the ledger are two files. If the CSV is written but the
    ledger cannot be, the result says exactly that and gives the CSV path.
    This function never sets ``snapshot.state`` or ``snapshot.result_message``;
    the runner does.

    Args:
        config: The site settings.
        pages: The pages of the run, in order.
        output_directory: The folder for the CSV and the ledger.
        run_timestamp: The ledger timestamp, for example
            ``2026-12-07T14:30:00+05:30``.
        snapshot: The run's progress, updated here.
        reporter: Receives the snapshot after each change.

    Returns:
        The outcome. A failed result writes nothing, except in the one case
        where the CSV was written and then the ledger could not be. Nothing
        is raised for bad data, for a file that cannot be written, or for a
        previous CSV or ledger that is not valid text in the settings'
        encoding.
    """
    # a. Read the tables. The first page that cannot be read stops the run.
    snapshot.status_text = "Reading tables"
    reporter.report(snapshot)
    tables: list[ParsedTable] = []
    for page in pages:
        try:
            tables.append(parse_table(page.html, config.table.selector))
        except (TableNotFoundError, TableShapeError) as error:
            return _failed(
                f"Page {page.number} could not be read: {error} Page: {_where(page)}", None
            )

    # b. Build, sort and renumber the records.
    try:
        unsorted_records = build_records(tables, config.columns)
    except RecordBuildError as error:
        return _failed(f"The records could not be built: {error}", None)
    records = sort_and_renumber(unsorted_records, config.output.sort_by, config.columns)

    # c. Show the counts, so the user sees them even when a check fails.
    snapshot.status_text = "Checking counts"
    snapshot.rows_collected = len(records)
    snapshot.records = records
    snapshot.expected_total_rows = config.validation.expected_total_rows
    snapshot.prefix_counts_expected = dict(config.validation.expected_prefix_counts)
    snapshot.prefix_counts_found = _prefix_counts_found(records, config)
    reporter.report(snapshot)

    # d. Run every check. Any failure means nothing is written.
    report = run_checks(tables, records, config)
    if not report.passed:
        return _failed(_checks_failed_message(report, pages, tables, config), report)

    # e. Save: first the CSV, then the ledger.
    snapshot.status_text = "Saving"
    reporter.report(snapshot)
    csv_path = output_directory / config.output.csv_file_name
    ledger_path = output_directory / config.output.ledger_file_name
    column_names = [column.name for column in config.columns]
    try:
        output_directory.mkdir(parents=True, exist_ok=True)
        previous = read_csv(csv_path, config.output.encoding) if csv_path.exists() else None
        # The changes are worked out before the CSV is replaced, so a previous
        # CSV in the wrong shape stops the run before anything is written.
        entries = compute_changes(previous, records, config.output, run_timestamp)
        write_csv_atomically(csv_path, column_names, records, config.output.encoding)
    except (CsvFormatError, LedgerError, OSError) as error:
        return _failed(f"Saving failed, nothing was written: {error}", report)
    except UnicodeDecodeError as error:
        # The previous CSV is not text in the settings' encoding.
        return _failed(
            f"Saving failed, nothing was written: {csv_path} is not valid "
            f"{config.output.encoding} text: {error}",
            report,
        )

    try:
        append_ledger(ledger_path, entries, config.output.ledger_key_header, config.output.encoding)
    except (LedgerError, OSError) as error:
        # The one accepted gap: the CSV is already in place, so say so exactly.
        return RunResult(
            False,
            f"The CSV was written to {csv_path}, but the ledger was not updated: {error}",
            csv_path,
            (),
            report,
        )
    except UnicodeDecodeError as error:
        # The ledger already there is not text in the settings' encoding.
        return RunResult(
            False,
            f"The CSV was written to {csv_path}, but the ledger was not updated: "
            f"{ledger_path} is not valid {config.output.encoding} text: {error}",
            csv_path,
            (),
            report,
        )

    # f. Success.
    message = f"Saved {len(records)} rows to {csv_path}. Ledger: {_ledger_summary(entries)}."
    return RunResult(True, message, csv_path, tuple(entries), report)
