"""Tests for writing the output CSV safely and reading it back."""

from pathlib import Path

import pytest

from lsg_scraper.output.csv_writer import (
    CsvFormatError,
    read_csv,
    write_csv_atomically,
    write_text_atomically,
)
from lsg_scraper.processing.records import Record

COLUMNS = ["Slno", "Localbody Name", "Localbody Code", "Website"]
ENCODING = "utf-8-sig"


def _record(slno: str, name: str, code: str, website: str) -> Record:
    return {"Slno": slno, "Localbody Name": name, "Localbody Code": code, "Website": website}


def test_exact_bytes_with_bom_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    write_csv_atomically(path, COLUMNS, [_record("1", "Adat", "G080601", "https://a/")], ENCODING)
    assert path.read_bytes() == (
        b"\xef\xbb\xbfSlno,Localbody Name,Localbody Code,Website\r\n1,Adat,G080601,https://a/\r\n"
    )


def test_round_trip_keeps_every_value(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    records = [
        _record("1", "അടാട്ട് Grama Panchayat", "G080601", "https://a/"),
        _record("2", 'Name, with "quotes"', "G080602", "https://b/"),
        _record("3", "Two\nlines", "G080603", ""),
        _record("4", "  inner  spaces  ", "G080604", "https://d/"),
    ]
    write_csv_atomically(path, COLUMNS, records, ENCODING)
    assert read_csv(path, ENCODING) == records


def test_values_are_written_in_column_order(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    record = {"Website": "https://a/", "Slno": "1", "Localbody Code": "G1", "Localbody Name": "N"}
    write_csv_atomically(path, COLUMNS, [record], ENCODING)
    lines = path.read_text(encoding=ENCODING).splitlines()
    assert lines == ["Slno,Localbody Name,Localbody Code,Website", "1,N,G1,https://a/"]


def test_no_records_write_the_header_only(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    write_csv_atomically(path, COLUMNS, [], ENCODING)
    assert path.read_bytes() == b"\xef\xbb\xbfSlno,Localbody Name,Localbody Code,Website\r\n"
    assert read_csv(path, ENCODING) == []


def test_record_with_other_columns_writes_nothing(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    good = _record("1", "N", "G1", "w")
    bad = {"Slno": "2", "Localbody Name": "N", "Localbody Code": "G2"}
    with pytest.raises(CsvFormatError) as caught:
        write_csv_atomically(path, COLUMNS, [good, bad], ENCODING)
    assert "Record 2" in str(caught.value)
    assert list(tmp_path.iterdir()) == []


def test_existing_file_is_replaced(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    path.write_bytes(b"old content that is longer than the new file\n" * 50)
    write_csv_atomically(path, COLUMNS, [_record("1", "N", "G1", "w")], ENCODING)
    assert read_csv(path, ENCODING) == [_record("1", "N", "G1", "w")]
    assert [item.name for item in tmp_path.iterdir()] == ["out.csv"]


def test_failed_move_keeps_the_old_file_and_no_temporary_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "out.csv"
    path.write_bytes(b"old")

    def _refuse(self: Path, target: Path) -> Path:
        raise OSError("disk full")

    monkeypatch.setattr(Path, "replace", _refuse)
    with pytest.raises(OSError, match="disk full"):
        write_csv_atomically(path, COLUMNS, [_record("1", "N", "G1", "w")], ENCODING)
    assert path.read_bytes() == b"old"
    assert [item.name for item in tmp_path.iterdir()] == ["out.csv"]


def test_missing_folder_is_not_created(tmp_path: Path) -> None:
    path = tmp_path / "missing" / "out.txt"
    with pytest.raises(FileNotFoundError):
        write_text_atomically(path, "text", ENCODING)
    assert not (tmp_path / "missing").exists()


def test_write_text_keeps_line_endings(tmp_path: Path) -> None:
    path = tmp_path / "out.txt"
    write_text_atomically(path, "a\r\nb\nc", "utf-8")
    assert path.read_bytes() == b"a\r\nb\nc"


def test_empty_file_has_no_header(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    path.write_bytes(b"")
    with pytest.raises(CsvFormatError):
        read_csv(path, ENCODING)


def test_row_with_wrong_number_of_values_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    path.write_bytes(b"a,b\r\n1,2\r\n3\r\n")
    with pytest.raises(CsvFormatError) as caught:
        read_csv(path, ENCODING)
    assert "data row 2" in str(caught.value)


def test_repeated_header_names_are_refused(tmp_path: Path) -> None:
    path = tmp_path / "out.csv"
    path.write_bytes(b"a,b,a\r\n1,2,3\r\n")
    with pytest.raises(CsvFormatError):
        read_csv(path, ENCODING)
