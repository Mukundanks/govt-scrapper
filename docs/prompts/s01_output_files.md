# Prompt s01_output_files: write the CSV safely and keep the update ledger

| Field | Value |
| --- | --- |
| Prompt ID | `s01_output_files` |
| Sprint | 1, wave 3 (runs in parallel with `s01_validation_checks`) |
| Engineer | Engineer A (moved from Engineer B by drift D-002) |
| Branch | `feature/s01_output_files`, from `main`, in its own worktree |
| Status | Ready (O-21 and O-22 accepted 2026-12-07) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, sections 4.1 and 4.2; drift D-002 in `docs/MISTAKES_AND_DRIFTS.md`; client decisions O-21 and O-22 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create this engineer's own worktree, as in waves 1 and 2. The folder `D:\Study\open_source\scrapper_worktrees` no longer exists; the first `worktree add` of this wave creates it again, next to the project folder, so the engineer's copy is outside the project. Run in PowerShell:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s01_output_files D:\Study\open_source\scrapper_worktrees\s01_output_files main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s01_output_files` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

On a throw-away clone of `main` (`25a4ed6`) in the manager's temporary folder: baseline 195 passed. The two test files below, with a trial implementation that follows Step 3, gave 27 new tests and 222 passed, 4 of 4 PASS (ruff check, ruff format, mypy strict, pytest). With `s01_validation_checks` also applied: 237 passed, 4 of 4 PASS. Traps found on the way: `tempfile.NamedTemporaryFile` without `with` trips ruff SIM115, so Step 3 uses `tempfile.mkstemp`; on Windows, `Path.write_text` turns `\r\n` into `\r\r\n`, so the tests write exact bytes. Pre-commit hooks were not run by the manager. The clone was not committed anywhere.

---

TASK: Implement `src/lsg_scraper/output/csv_writer.py` and `src/lsg_scraper/output/ledger.py`, with the two given test files and a README update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` sections 4.1, 4.2 and 5 (first paragraph), then `output/README.md` (the data folder's guide to both files), `src/lsg_scraper/output/csv_writer.py`, `src/lsg_scraper/output/ledger.py`, `src/lsg_scraper/processing/records.py` (`Record`), `src/lsg_scraper/config/models.py` (`OutputSettings`) and the `[output]` part of `sites/lsgkerala_websites.toml`.
- The spec's rule is "do not write wrong data". A failed run must leave the CSV and the ledger exactly as they were. So every file is written to a temporary file in the same folder first, then moved over the real file in one step. The ledger is append-only in content, but each append rewrites the whole file this way, so a crash can never leave half a line (O-21).
- `output` was owned by Engineer B in spec section 10. The client moved it to you (Engineer A) for this wave, logged as drift D-002. From now on you own its bugs, and the package README says so (Step 5).
- Another engineer is working at the same time in a different worktree on `validation`. Do not touch any file outside the list in DO NOT.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in your `fetching` work. Small private helpers are welcome. Replace every "Raises: NotImplementedError: Until Sprint 1." with the real Raises section.
- No network access, ever.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\s01_output_files`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s01_output_files`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s01_output_files.md` prints that path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `195 passed`.

**Step 2. Do not create a branch.** The client already created `feature/s01_output_files` with the worktree. Stay on it.

**Step 3. Change the two modules.** Keep every existing name and signature (`write_csv_atomically`, `read_csv`, `ChangeType`, `LedgerEntry`, `compute_changes`, `append_ledger`). Follow these rules exactly; the tests in Step 4 check each one.

a. **`csv_writer.py`: new exception.** Directly after the imports, add `class CsvFormatError(Exception)` with the docstring `"""Records do not fit the header, or a CSV file is not in the expected shape."""`.

b. **`csv_writer.py`: new function `write_text_atomically(path: Path, text: str, encoding: str) -> None`**, placed before `write_csv_atomically`:
   1. Create the temporary file with `tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")`. (Not `NamedTemporaryFile`: without `with` it trips ruff SIM115.) The folder must already exist; this function never creates folders, so a missing folder raises `FileNotFoundError`.
   2. Open it with `os.fdopen(descriptor, "w", encoding=encoding, newline="")` in a `with` block. `newline=""` writes the text's line endings exactly as given. Write the text, `flush()`, then `os.fsync(handle.fileno())` so the data is on disk before the move.
   3. Move it over `path` with `temp_path.replace(path)` (the `Path.replace` method, one step; the tests replace this method to simulate a failure, so do not use `os.replace`).
   4. If anything in 2 or 3 raises (`except BaseException`, so Ctrl+C too), delete the temporary file (`unlink(missing_ok=True)`) and raise the same exception again. The old file at `path` is then unchanged.

c. **`write_csv_atomically(path, column_names, records, encoding)`**:
   1. Check every record before writing anything: its keys, as a set, must equal `column_names` as a set. If not, raise `CsvFormatError` with a message that starts with `Record <n>` (n counted from 1) and names both column lists.
   2. Build the whole CSV text in memory with `csv.writer` on `io.StringIO(newline="")`, using the default dialect (CRLF line endings, quotes only where needed; `.gitattributes` already keeps `output/*.csv` exactly as written). First the header row `column_names`, then one row per record with its values in `column_names` order.
   3. Write it with `write_text_atomically(path, text, encoding)`. With `utf-8-sig` the file starts with a BOM.

d. **`read_csv(path, encoding)`**:
   1. Open with `encoding` and `newline=""`, and read every row with `csv.reader`. A missing file raises `FileNotFoundError` as usual (the pipeline checks first whether a previous CSV exists).
   2. No rows at all (empty file): raise `CsvFormatError` (no header row).
   3. A header name used twice: raise `CsvFormatError`.
   4. A data row with a different number of values than the header: raise `CsvFormatError` with a message containing `data row <n>`, where n counts data rows from 1 (the header is not counted).
   5. Return one `Record` per data row, header name to value, in file order. A file with a header only gives `[]`.

e. **`ledger.py`: new exception.** Directly after the imports, add `class LedgerError(Exception)` with the docstring `"""The records or the ledger file cannot be compared or appended safely."""`. Add `from lsg_scraper.output.csv_writer import write_text_atomically` to the imports.

f. **`compute_changes(previous, current, output_settings, run_timestamp)`**. Below, "key column" is `output_settings.ledger_key_column` and "tracked columns" are the pairs in `output_settings.ledger_tracked_columns`, in settings order.
   1. Check `current` first, then `previous` when it is not `None`: every record must have the key column and every tracked column, else raise `LedgerError` naming the missing column and saying whether the previous or current records lack it. No key value may appear twice in the same list, else raise `LedgerError` naming the key with `repr`.
   2. `previous is None` (first run): return exactly one entry: `LedgerEntry(run_timestamp, ChangeType.INITIAL_LOAD, "", "", "", str(len(current)))`.
   3. Otherwise go through every key found in either list, in plain text order (`sorted`):
      - only in `previous`: `LedgerEntry(run_timestamp, ChangeType.REMOVED, key, "", "", "")`;
      - only in `current`: `LedgerEntry(run_timestamp, ChangeType.ADDED, key, "", "", "")`;
      - in both: for each tracked column whose two values differ (exact text comparison, nothing stripped), `LedgerEntry(run_timestamp, <its change type>, key, <column>, <old value>, <new value>)`.
      Columns that are not tracked (for example `Slno`) are never compared. A changed code (for example `M...` to `C...`) therefore gives one `added` and one `removed` line (O-22).
   4. If step 3 gave no entries, return exactly one: `LedgerEntry(run_timestamp, ChangeType.NO_CHANGES, "", "", "", str(len(current)))`.

g. **`append_ledger(path, entries, key_header, encoding)`**:
   1. `entries` empty: raise `LedgerError` and write nothing.
   2. The header row is `run_timestamp`, `change_type`, `<key_header>`, `field`, `old_value`, `new_value`.
   3. If `path` exists, read its whole text with `encoding` and `newline=""`. If that text is not empty: its first CSV row must equal the header row, and the text must end with `"\n"`; otherwise raise `LedgerError` and write nothing.
   4. Build the lines to add with `csv.writer` on `io.StringIO(newline="")` (default dialect): the header row first only when the file is missing or empty, then one row per entry in the field order of `LedgerEntry`.
   5. Write the existing text plus the new lines with `write_text_atomically(path, ..., encoding)`. With `utf-8-sig`, reading drops the BOM and writing adds one, so the file always has exactly one BOM at the start.

h. Update the module docstrings and every function docstring so they describe these rules in a few plain lines, with accurate Args, Returns and Raises. Remove every `raise NotImplementedError` line. Keep the docstrings of `ChangeType` and `LedgerEntry`.

**Step 4. Create the two test files** with exactly this content (the manager ran them against a trial implementation). Do not change them. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and report. `tests/test_csv_writer.py` contains Malayalam text on purpose; keep it, and save both files as UTF-8 with LF line endings.

`tests/test_csv_writer.py`:

```python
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
```

`tests/test_ledger.py`:

```python
"""Tests for working out ledger lines and appending them to the ledger file."""

from pathlib import Path

import pytest

from lsg_scraper.config import load_site_config
from lsg_scraper.output.csv_writer import read_csv
from lsg_scraper.output.ledger import (
    ChangeType,
    LedgerEntry,
    LedgerError,
    append_ledger,
    compute_changes,
)
from lsg_scraper.processing.records import Record

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml").output
TIME = "2026-12-07T14:30:00+05:30"
ENCODING = "utf-8-sig"
HEADER_LINE = "run_timestamp,change_type,localbody_code,field,old_value,new_value"


def _record(code: str, name: str = "Name", website: str = "https://a/") -> Record:
    return {"Slno": "1", "Localbody Name": name, "Localbody Code": code, "Website": website}


def _entry(
    change_type: str, key: str = "", field: str = "", old: str = "", new: str = ""
) -> LedgerEntry:
    return LedgerEntry(TIME, change_type, key, field, old, new)


def test_first_run_is_one_initial_load_line() -> None:
    current = [_record("G000001"), _record("G000002")]
    assert compute_changes(None, current, OUTPUT, TIME) == [_entry("initial_load", new="2")]


def test_same_data_is_one_no_changes_line() -> None:
    records = [_record("G000001"), _record("G000002")]
    changed_serial = [dict(record, Slno="9") for record in records]
    assert compute_changes(records, changed_serial, OUTPUT, TIME) == [_entry("no_changes", new="2")]


def test_added_and_removed_in_key_order() -> None:
    previous = [_record("G000003"), _record("G000001")]
    current = [_record("G000002"), _record("G000001"), _record("B000009")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("added", "B000009"),
        _entry("added", "G000002"),
        _entry("removed", "G000003"),
    ]


def test_changed_code_is_one_removed_and_one_added_line() -> None:
    previous = [_record("M000001", "Town")]
    current = [_record("C000001", "Town")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("added", "C000001"),
        _entry("removed", "M000001"),
    ]


def test_tracked_columns_changes_in_settings_order() -> None:
    previous = [_record("G000001", "Old name", "https://old/"), _record("G000002", "Same")]
    current = [_record("G000001", "New name", "https://new/"), _record("G000002", "Same")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("name_changed", "G000001", "Localbody Name", "Old name", "New name"),
        _entry("website_changed", "G000001", "Website", "https://old/", "https://new/"),
    ]


def test_values_are_compared_exactly() -> None:
    previous = [_record("G000001", "Name")]
    current = [_record("G000001", "Name ")]
    assert compute_changes(previous, current, OUTPUT, TIME) == [
        _entry("name_changed", "G000001", "Localbody Name", "Name", "Name ")
    ]


def test_change_types_are_plain_text() -> None:
    entry = compute_changes(None, [], OUTPUT, TIME)[0]
    assert entry.change_type == ChangeType.INITIAL_LOAD
    assert entry == _entry("initial_load", new="0")


@pytest.mark.parametrize("which", ["previous", "current"])
def test_repeated_key_is_refused(which: str) -> None:
    once = [_record("G000001")]
    twice = [_record("G000001"), _record("G000001", "Other")]
    previous, current = (twice, once) if which == "previous" else (once, twice)
    with pytest.raises(LedgerError) as caught:
        compute_changes(previous, current, OUTPUT, TIME)
    assert "G000001" in str(caught.value)


def test_previous_csv_without_a_tracked_column_is_refused() -> None:
    previous = [{"Slno": "1", "Localbody Name": "N", "Localbody Code": "G000001"}]
    with pytest.raises(LedgerError) as caught:
        compute_changes(previous, [_record("G000001")], OUTPUT, TIME)
    assert "Website" in str(caught.value)


def test_new_ledger_gets_bom_header_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    append_ledger(path, [_entry("initial_load", new="1200")], "localbody_code", ENCODING)
    assert path.read_bytes() == (
        b"\xef\xbb\xbf"
        + HEADER_LINE.encode()
        + b"\r\n"
        + TIME.encode()
        + b",initial_load,,,,1200\r\n"
    )


def test_second_append_adds_lines_only(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    append_ledger(path, [_entry("initial_load", new="2")], "localbody_code", ENCODING)
    append_ledger(
        path,
        [
            _entry("name_changed", "G000001", "Localbody Name", "Old, name", 'New "name"'),
            _entry("removed", "G000002"),
        ],
        "localbody_code",
        ENCODING,
    )
    data = path.read_bytes()
    assert data.count(b"\xef\xbb\xbf") == 1
    assert data.count(HEADER_LINE.encode()) == 1
    rows = read_csv(path, ENCODING)
    assert [row["change_type"] for row in rows] == ["initial_load", "name_changed", "removed"]
    assert rows[1]["old_value"] == "Old, name"
    assert rows[1]["new_value"] == 'New "name"'
    assert [item.name for item in tmp_path.iterdir()] == ["ledger.csv"]


def test_ledger_with_another_header_is_left_unchanged(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    path.write_bytes(b"run_timestamp,change_type,code,field,old_value,new_value\r\n")
    before = path.read_bytes()
    with pytest.raises(LedgerError):
        append_ledger(path, [_entry("no_changes", new="1")], "localbody_code", ENCODING)
    assert path.read_bytes() == before


def test_ledger_without_a_final_line_break_is_left_unchanged(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    path.write_bytes((HEADER_LINE + "\r\n" + TIME + ",no_changes,,,,1").encode())
    before = path.read_bytes()
    with pytest.raises(LedgerError):
        append_ledger(path, [_entry("no_changes", new="1")], "localbody_code", ENCODING)
    assert path.read_bytes() == before


def test_no_entries_write_nothing(tmp_path: Path) -> None:
    path = tmp_path / "ledger.csv"
    with pytest.raises(LedgerError):
        append_ledger(path, [], "localbody_code", ENCODING)
    assert not path.exists()
```

**Step 5. Replace the whole content of `src/lsg_scraper/output/README.md`** with exactly this (only the Owner line and the two file lines change):

```markdown
# output

Owner: Engineer A (moved from Engineer B by drift D-002)
Sprint: 1
Job: CSV writing and the update ledger.
May import: `lsg_scraper.config` and `lsg_scraper.processing` (for `Record`) only.

## Files

- `csv_writer.py`: `CsvFormatError`, `write_text_atomically` (temporary file in the same folder, then one move), `write_csv_atomically` and `read_csv`. CSV files use the `csv` module's standard form: CRLF line endings, quotes only where needed.
- `ledger.py`: `LedgerError`, `ChangeType`, `LedgerEntry`, `compute_changes` and `append_ledger`. Rows are matched by the key column; a repeated key or a missing column stops the run. Each append rewrites the whole ledger through `write_text_atomically`.
```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `222 passed`.
- Check that the five files have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell**, so the message gets no hidden byte-order mark (M-004), and in the terminal so the hooks run. Use a here-document with the exact message in COMMIT: `git commit -F - <<'EOF'`, then the message lines, then `EOF`.

DO NOT:
- Do not change any file other than `src/lsg_scraper/output/csv_writer.py`, `src/lsg_scraper/output/ledger.py`, `src/lsg_scraper/output/README.md` and the new `tests/test_csv_writer.py` and `tests/test_ledger.py`. In particular, do not touch the data folder `output/` at the project root (its `README.md` stays as it is).
- Do not touch `validation`, `pipeline`, `processing`, `fetching` or any other package.
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- No `assert` in `src/`. Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `222 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly 5 files changed: `src/lsg_scraper/output/README.md`, `src/lsg_scraper/output/csv_writer.py`, `src/lsg_scraper/output/ledger.py`, `tests/test_csv_writer.py` and `tests/test_ledger.py`.
4. `uv run pytest tests/test_csv_writer.py tests/test_ledger.py -v`: 27 passed. Paste the list of test IDs.
5. `git hash-object tests/test_csv_writer.py tests/test_ledger.py`: prints `7b949a3c36304065d2790ba123c24e25c1c460d3` and then `e5a1be129ad1ea91e5f96b8fa6883b72a683888f`.
6. `git ls-files --eol src/lsg_scraper/output/csv_writer.py src/lsg_scraper/output/ledger.py src/lsg_scraper/output/README.md tests/test_csv_writer.py tests/test_ledger.py`: all five show `i/lf`.
7. `git log -1 --format=%B | head -c 5` (in Git Bash): prints `feat(`. Then `git log --oneline -2`: your commit on top of `main`'s last commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s01_output_files): write the CSV safely and keep the update ledger

Every file is written to a temporary file in the same folder, then moved
into place in one step. The CSV reads back exactly as written. The ledger
matches runs by key, refuses repeated keys and is rewritten on append.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
