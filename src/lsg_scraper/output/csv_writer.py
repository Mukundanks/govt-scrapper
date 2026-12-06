"""Write and read the output CSV file."""

from collections.abc import Sequence
from pathlib import Path

from lsg_scraper.processing.records import Record


def write_csv_atomically(
    path: Path, column_names: Sequence[str], records: Sequence[Record], encoding: str
) -> None:
    """Write records to a CSV file so that a failure never leaves half a file.

    The data is written to a temporary file in the same folder first, then
    moved over ``path`` in one step (spec section 4.1).

    Args:
        path: The final CSV path.
        column_names: The header row, in order.
        records: The rows to write.
        encoding: The text encoding, for example ``utf-8-sig``.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")


def read_csv(path: Path, encoding: str) -> list[Record]:
    """Read a CSV file written by ``write_csv_atomically``.

    Args:
        path: The CSV path.
        encoding: The text encoding, for example ``utf-8-sig``.

    Returns:
        One record per data row, keyed by header name.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer B")
