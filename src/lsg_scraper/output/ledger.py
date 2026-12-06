"""Compare a run with the previous CSV and append the changes to the ledger."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from lsg_scraper.config import OutputSettings
from lsg_scraper.processing.records import Record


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


def compute_changes(
    previous: Sequence[Record] | None,
    current: Sequence[Record],
    output_settings: OutputSettings,
    run_timestamp: str,
) -> list[LedgerEntry]:
    """Work out the ledger lines for one successful run (spec section 4.2).

    - No previous CSV: one ``initial_load`` line giving the row count.
    - A key only in ``current``: ``added``. Only in ``previous``: ``removed``.
    - A tracked column's value changed: that column's change type.
    - Nothing changed: one ``no_changes`` line.

    Rows are matched by ``ledger_key_column``.

    Args:
        previous: Records of the previous CSV, or None if there is none.
        current: Records of this run.
        output_settings: The ``[output]`` settings.
        run_timestamp: ISO 8601 time of this run.

    Returns:
        The ledger lines, never empty.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")


def append_ledger(
    path: Path, entries: Sequence[LedgerEntry], key_header: str, encoding: str
) -> None:
    """Append lines to the ledger CSV, writing the header row if the file is new.

    The ledger columns are ``run_timestamp``, ``change_type``, ``key_header``,
    ``field``, ``old_value``, ``new_value``.

    Args:
        path: The ledger CSV path.
        entries: The lines to append.
        key_header: Header of the key column, for example ``localbody_code``.
        encoding: The text encoding, for example ``utf-8-sig``.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")
