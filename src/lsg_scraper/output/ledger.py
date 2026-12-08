"""Compare a run with the previous CSV and append the changes to the ledger.

Rows are matched between runs by the key column (spec section 4.2). A
repeated key or a missing column stops the run instead of guessing. The
ledger only ever grows, but each append rewrites the whole file through
``write_text_atomically``, so a crash never leaves half a line (O-21).
"""

import csv
import io
from collections.abc import Sequence
from dataclasses import astuple, dataclass
from enum import StrEnum
from pathlib import Path

from lsg_scraper.config import OutputSettings
from lsg_scraper.output.csv_writer import write_text_atomically
from lsg_scraper.processing.records import Record


class LedgerError(Exception):
    """The records or the ledger file cannot be compared or appended safely."""


class ChangeType(StrEnum):
    """Ledger change types that do not depend on a column.

    Column-change types (for example ``name_changed``) come from the
    settings file's ``[output.ledger_tracked_columns]`` table.
    """

    INITIAL_LOAD = "initial_load"
    ADDED = "added"
    REMOVED = "removed"
    NO_CHANGES = "no_changes"


@dataclass(frozen=True, slots=True)
class LedgerEntry:
    """One line of the update ledger.

    Attributes:
        run_timestamp: ISO 8601 time of the run, with UTC offset.
        change_type: A ChangeType value or a column-change type.
        key: The ledger key value (for example a Localbody Code).
        field: The changed column, or empty when not about one column.
        old_value: The value before, or empty.
        new_value: The value after, or empty.
    """

    run_timestamp: str
    change_type: str
    key: str
    field: str
    old_value: str
    new_value: str


def _records_by_key(
    records: Sequence[Record], which: str, key_column: str, needed_columns: Sequence[str]
) -> dict[str, Record]:
    """Check one list of records and index it by its key value.

    Args:
        records: The records to check.
        which: ``"previous"`` or ``"current"``, used in error messages.
        key_column: The column that identifies a row.
        needed_columns: Every column the comparison reads, key column included.

    Returns:
        Each record under its key value.

    Raises:
        LedgerError: If a record lacks a needed column, or a key value
            appears twice.
    """
    by_key: dict[str, Record] = {}
    for record in records:
        for column in needed_columns:
            if column not in record:
                raise LedgerError(f"The {which} records lack the column {column!r}")
        key = record[key_column]
        if key in by_key:
            raise LedgerError(f"The {which} records have the key {key!r} twice")
        by_key[key] = record
    return by_key


def compute_changes(
    previous: Sequence[Record] | None,
    current: Sequence[Record],
    output_settings: OutputSettings,
    run_timestamp: str,
) -> list[LedgerEntry]:
    """Work out the ledger lines for one successful run (spec section 4.2).

    - No previous CSV: one ``initial_load`` line giving the row count.
    - Otherwise, for every key in either list, in sorted order:
      only in ``previous`` gives ``removed``, only in ``current`` gives
      ``added``, and in both gives one line per tracked column whose value
      differs (exact text comparison), in settings order.
    - Nothing changed: one ``no_changes`` line giving the row count.

    Rows are matched by ``ledger_key_column``. Untracked columns (for
    example ``Slno``) are never compared, and a changed key counts as one
    ``added`` and one ``removed`` line (O-22).

    Args:
        previous: Records of the previous CSV, or None if there is none.
        current: Records of this run.
        output_settings: The ``[output]`` settings.
        run_timestamp: ISO 8601 time of this run.

    Returns:
        The ledger lines, never empty.

    Raises:
        LedgerError: If a record lacks the key column or a tracked column,
            or a key value appears twice in the same list.
    """
    key_column = output_settings.ledger_key_column
    tracked = output_settings.ledger_tracked_columns
    needed_columns = [key_column, *(column for column, _ in tracked)]

    # Check current first, so a broken run is reported before an old file.
    current_by_key = _records_by_key(current, "current", key_column, needed_columns)
    if previous is None:
        return [LedgerEntry(run_timestamp, ChangeType.INITIAL_LOAD, "", "", "", str(len(current)))]
    previous_by_key = _records_by_key(previous, "previous", key_column, needed_columns)

    entries: list[LedgerEntry] = []
    for key in sorted(previous_by_key.keys() | current_by_key.keys()):
        old_record = previous_by_key.get(key)
        new_record = current_by_key.get(key)
        if new_record is None:
            entries.append(LedgerEntry(run_timestamp, ChangeType.REMOVED, key, "", "", ""))
        elif old_record is None:
            entries.append(LedgerEntry(run_timestamp, ChangeType.ADDED, key, "", "", ""))
        else:
            for column, change_type in tracked:
                old_value = old_record[column]
                new_value = new_record[column]
                if old_value != new_value:
                    entries.append(
                        LedgerEntry(run_timestamp, change_type, key, column, old_value, new_value)
                    )

    if not entries:
        return [LedgerEntry(run_timestamp, ChangeType.NO_CHANGES, "", "", "", str(len(current)))]
    return entries


def append_ledger(
    path: Path, entries: Sequence[LedgerEntry], key_header: str, encoding: str
) -> None:
    """Append lines to the ledger CSV, writing the header row if the file is new.

    The ledger columns are ``run_timestamp``, ``change_type``, ``key_header``,
    ``field``, ``old_value``, ``new_value``. An existing, non-empty ledger
    must start with that header row and end with a line break. The old text
    plus the new lines is written back with ``write_text_atomically``.

    Args:
        path: The ledger CSV path. Its folder must already exist.
        entries: The lines to append. Must not be empty.
        key_header: Header of the key column, for example ``localbody_code``.
        encoding: The text encoding, for example ``utf-8-sig``. Reading
            drops a BOM and writing adds one, so the file keeps exactly one.

    Raises:
        LedgerError: If ``entries`` is empty, or the existing ledger has
            another header row or does not end with a line break. Nothing
            is written then.
        UnicodeDecodeError: If the existing ledger is not valid text in
            ``encoding`` (a subclass of ``ValueError``). Nothing is written
            then.
        FileNotFoundError: If the folder of ``path`` does not exist.
        OSError: If reading, writing or moving the file fails.
    """
    if not entries:
        raise LedgerError("No ledger entries to append")

    header = ["run_timestamp", "change_type", key_header, "field", "old_value", "new_value"]

    existing_text = ""
    if path.exists():
        # newline="" keeps the file's CRLF line endings exactly as they are.
        with path.open(encoding=encoding, newline="") as handle:
            existing_text = handle.read()

    if existing_text:
        first_row = next(csv.reader(io.StringIO(existing_text, newline="")), [])
        if first_row != header:
            raise LedgerError(f"{path} starts with {first_row}, expected {header}")
        # Without a final line break the first new line would join the last old one.
        if not existing_text.endswith("\n"):
            raise LedgerError(f"{path} does not end with a line break")

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    if not existing_text:
        writer.writerow(header)
    for entry in entries:
        writer.writerow(astuple(entry))

    write_text_atomically(path, existing_text + buffer.getvalue(), encoding)
