"""Write and read the output CSV file.

Every file is written to a temporary file in the same folder first, then
moved over the real file in one step. A failure therefore leaves the old
file exactly as it was (spec section 4.1: do not write wrong data).

CSV files use the ``csv`` module's standard form: CRLF line endings and
quotes only where a value needs them.
"""

import csv
import io
import os
import tempfile
from collections.abc import Sequence
from pathlib import Path

from lsg_scraper.processing.records import Record


class CsvFormatError(Exception):
    """Records do not fit the header, or a CSV file is not in the expected shape."""


def write_text_atomically(path: Path, text: str, encoding: str) -> None:
    """Write text to a file so that a failure never leaves half a file.

    The text goes to a temporary file in the same folder, is forced onto
    the disk, and is then moved over ``path`` in one step. If anything
    fails, the temporary file is deleted and ``path`` is unchanged.

    Args:
        path: The final file path. Its folder must already exist.
        text: The full file content. Line endings are written exactly as given.
        encoding: The text encoding, for example ``utf-8-sig``.

    Raises:
        FileNotFoundError: If the folder of ``path`` does not exist. This
            function never creates folders.
        OSError: If writing or moving the file fails.
    """
    # The temporary file must be in the same folder: a move inside one
    # folder (one disk) is a single step, a move between disks is not.
    descriptor, temp_name = tempfile.mkstemp(
        dir=path.parent, prefix=f".{path.name}.", suffix=".tmp"
    )
    temp_path = Path(temp_name)
    try:
        # newline="" stops Python from changing "\n" into the system's line ending.
        with os.fdopen(descriptor, "w", encoding=encoding, newline="") as handle:
            handle.write(text)
            handle.flush()
            # Make sure the data is on the disk before the move makes it the real file.
            os.fsync(handle.fileno())
        temp_path.replace(path)
    except BaseException:
        # BaseException also covers Ctrl+C. Clean up, then let the error go on.
        temp_path.unlink(missing_ok=True)
        raise


def write_csv_atomically(
    path: Path, column_names: Sequence[str], records: Sequence[Record], encoding: str
) -> None:
    """Write records to a CSV file so that a failure never leaves half a file.

    Every record is checked before anything is written. The first row is
    ``column_names``; each record gives one row with its values in that
    order. The file is written with ``write_text_atomically``.

    Args:
        path: The final CSV path. Its folder must already exist.
        column_names: The header row, in order.
        records: The rows to write.
        encoding: The text encoding, for example ``utf-8-sig`` (adds a BOM).

    Raises:
        CsvFormatError: If a record's keys are not exactly ``column_names``.
            Nothing is written then.
        FileNotFoundError: If the folder of ``path`` does not exist.
        OSError: If writing or moving the file fails.
    """
    expected = set(column_names)
    for number, record in enumerate(records, start=1):
        if set(record) != expected:
            raise CsvFormatError(
                f"Record {number} has columns {sorted(record)}, expected {list(column_names)}"
            )

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(column_names)
    for record in records:
        writer.writerow([record[name] for name in column_names])

    write_text_atomically(path, buffer.getvalue(), encoding)


def read_csv(path: Path, encoding: str) -> list[Record]:
    """Read a CSV file written by ``write_csv_atomically``.

    The first row is the header. Every data row must have exactly one value
    per header name.

    Args:
        path: The CSV path.
        encoding: The text encoding, for example ``utf-8-sig`` (drops a BOM).

    Returns:
        One record per data row, header name to value, in file order.
        A file with a header only gives an empty list.

    Raises:
        FileNotFoundError: If the file does not exist.
        CsvFormatError: If the file is empty, a header name is used twice,
            or a data row has a different number of values than the header.
        UnicodeDecodeError: If the file is not valid text in ``encoding``
            (a subclass of ``ValueError``).
    """
    # newline="" lets the csv module handle line breaks inside quoted values.
    with path.open(encoding=encoding, newline="") as handle:
        rows = list(csv.reader(handle))

    if not rows:
        raise CsvFormatError(f"{path} has no header row")
    header = rows[0]
    if len(set(header)) != len(header):
        raise CsvFormatError(f"{path} has a header name used twice: {header}")

    records: list[Record] = []
    for number, row in enumerate(rows[1:], start=1):
        if len(row) != len(header):
            raise CsvFormatError(
                f"{path}: data row {number} has {len(row)} values, the header has {len(header)}"
            )
        records.append(dict(zip(header, row, strict=True)))
    return records
