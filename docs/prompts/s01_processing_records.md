# Prompt s01_processing_records: build, sort and renumber the output records

| Field | Value |
| --- | --- |
| Prompt ID | `s01_processing_records` |
| Sprint | 1, wave 2 (runs in parallel with `s01_fetching_helpers`) |
| Engineer | Engineer B |
| Branch | `feature/s01_processing_records`, from `main`, in its own worktree |
| Status | Ready (after the client accepts O-19) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, sections 4.1 and 9; client decision O-19 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create this engineer's own worktree (a second copy of the project on its own branch, next to the project folder, as in wave 1). Run in PowerShell:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s01_processing_records D:\Study\open_source\scrapper_worktrees\s01_processing_records main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s01_processing_records` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

On a throw-away clone of `main` (`ae52858`) in the manager's temporary folder: baseline 147 passed. The test file below, with a trial implementation that follows Step 3, gave 12 new tests and 159 passed in total, 4 of 4 PASS (ruff check, ruff format, mypy strict, pytest). With `s01_fetching_helpers` also applied: 195 passed. Trap noted for the engineer: ruff S101 forbids `assert` outside tests, so the `None` cases in Step 3c are handled with an error instead. The clones were not committed anywhere.

---

TASK: Implement `build_records` and `sort_and_renumber` in `src/lsg_scraper/processing/records.py`, with the given test file and a README update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` sections 4.1 and 9, then `src/lsg_scraper/processing/records.py`, `src/lsg_scraper/parsing/table_parser.py` (your wave 1 work, merged), `src/lsg_scraper/config/models.py` (`ColumnSpec`, `ColumnKind`) and the `[[columns]]` part of `sites/lsgkerala_websites.toml`.
- The output CSV is sorted by `Localbody Code`, and `Slno` is renumbered 1 to N in the new order. The Website value is `https://` + the link text + `/`, built from the column's template `https://{text}/`.
- Another engineer is working at the same time in a different worktree on `fetching`. Do not touch any file outside the list in DO NOT.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as you did in `table_parser.py`. Small private helpers are welcome. Replace every "Raises: NotImplementedError: Until Sprint 1." with the real Raises section (or remove it where nothing is raised).
- No network access, ever.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\s01_processing_records`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s01_processing_records`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s01_processing_records.md` prints that path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `147 passed`.

**Step 2. Do not create a branch.** The client already created `feature/s01_processing_records` with the worktree. Stay on it.

**Step 3. Change `src/lsg_scraper/processing/records.py`.** Keep `Record` and both function signatures. Follow these rules exactly; the tests in Step 4 check each one.

a. Add `ColumnKind` to the import from `lsg_scraper.config`.

b. Directly after the `Record = dict[str, str]` line (and its comment), add a new exception class `RecordBuildError(Exception)` with the docstring `"""A page's table lacks a column that an output column reads."""`.

c. **`build_records(tables, columns)`**:
   1. Go through the tables in order, numbering pages from 1.
   2. For each table, before its rows, find every `cell_text` column's source column **by header name** (`table.headers.index(...)`), not by position. If a `cell_text` column's `source_header` is `None`, or is not in that table's headers, raise `RecordBuildError` with a message that names the page number and the missing header (O-19). If a `cell_text` column's `template` is `None`, raise `RecordBuildError` too. Do this check even when the table has no rows. (The settings loader already rules these `None` cases out; the check exists because `assert` is not allowed outside tests, ruff S101.)
   3. For each row, build one `Record` with the keys in the order of `columns`: a `row_number` column gets `""`; a `cell_text` column gets `template.format(text=cell)`, where `cell` is the row's value under that column's source header. The cell text is passed as a value, so braces inside it (for example `a{b}c`) are kept as they are.
   4. Return the records in page order, then row order. No tables gives `[]`.

d. **`sort_and_renumber(records, sort_by, columns)`**:
   1. Sort with Python's `sorted(records, key=...)` on `record[sort_by]`: plain text order, ascending. `sorted` is stable, so records with equal values keep their order (O-19).
   2. Build a **new** dict for each record (do not change the input records or the input list).
   3. Every `row_number` column gets `str(n)`, with n counting from 1 in the sorted order.
   4. Return the new list. No records gives `[]`.

e. Update both docstrings so they describe these rules in a few plain lines, and keep Args, Returns and Raises accurate. Remove both `raise NotImplementedError` lines.

**Step 4. Create `tests/test_records.py`** with exactly this content (the manager ran it against a trial implementation). Do not change it. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and report.

```python
"""Tests for building output records, then sorting and renumbering them."""

from pathlib import Path

import pytest

from lsg_scraper.config import ColumnKind, ColumnSpec, load_site_config
from lsg_scraper.parsing.table_parser import ParsedTable, parse_table
from lsg_scraper.processing.records import (
    Record,
    RecordBuildError,
    build_records,
    sort_and_renumber,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "lsgkerala_websites"
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
COLUMNS = CONFIG.columns
COLUMN_NAMES = ["Slno", "Localbody Name", "Localbody Code", "Website"]
HEADERS = ("Slno", "Localbody Name", "Localbody Code", "Website")


def _page(file_name: str) -> ParsedTable:
    html = (FIXTURES_DIR / file_name).read_text(encoding="utf-8")
    return parse_table(html, CONFIG.table.selector)


def _record(slno: str, name: str, code: str) -> Record:
    return {"Slno": slno, "Localbody Name": name, "Localbody Code": code, "Website": "w"}


def test_first_page_builds_twenty_records() -> None:
    records = build_records([_page("page_000.html")], COLUMNS)
    assert len(records) == 20
    assert records[0] == {
        "Slno": "",
        "Localbody Name": "Adat Grama Panchayat",
        "Localbody Code": "G080601",
        "Website": "https://adatpanchayat.lsgkerala.gov.in/",
    }
    assert list(records[0]) == COLUMN_NAMES


def test_pages_are_kept_in_page_order() -> None:
    first, last = _page("page_000.html"), _page("page_059.html")
    records = build_records([first, last], COLUMNS)
    assert len(records) == 40
    assert records[19]["Localbody Code"] == first.rows[19][2]
    assert records[20]["Localbody Code"] == last.rows[0][2]


def test_columns_are_found_by_header_name_not_position() -> None:
    table = ParsedTable(
        headers=("Website", "Localbody Code", "Slno", "Localbody Name"),
        rows=(("x.example", "G000001", "1", "Some Panchayat"),),
    )
    assert build_records([table], COLUMNS) == [
        {
            "Slno": "",
            "Localbody Name": "Some Panchayat",
            "Localbody Code": "G000001",
            "Website": "https://x.example/",
        }
    ]


def test_cell_text_with_braces_is_kept_as_it_is() -> None:
    table = ParsedTable(headers=HEADERS, rows=(("1", "Name {x}", "G000001", "a{b}c"),))
    record = build_records([table], COLUMNS)[0]
    assert record["Localbody Name"] == "Name {x}"
    assert record["Website"] == "https://a{b}c/"


def test_missing_source_column_is_refused() -> None:
    good = ParsedTable(headers=HEADERS, rows=())
    bad = ParsedTable(headers=("Slno", "Localbody Name", "Website"), rows=())
    with pytest.raises(RecordBuildError) as caught:
        build_records([good, bad], COLUMNS)
    assert "Localbody Code" in str(caught.value)
    assert "2" in str(caught.value)


def test_no_tables_give_no_records() -> None:
    assert build_records([], COLUMNS) == []


def test_sort_and_renumber() -> None:
    records = [_record("", "Gamma", "G000002"), _record("", "Beta", "B000001")]
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    assert result == [_record("1", "Beta", "B000001"), _record("2", "Gamma", "G000002")]


def test_input_records_are_not_changed() -> None:
    records = [_record("", "Gamma", "G000002"), _record("", "Beta", "B000001")]
    before = [dict(record) for record in records]
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    assert records == before
    assert all(new is not old for new in result for old in records)


def test_equal_sort_values_keep_their_order() -> None:
    records = [_record("", "First", "G000001"), _record("", "Second", "G000001")]
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    assert [record["Localbody Name"] for record in result] == ["First", "Second"]


def test_real_pages_sort_by_code_with_new_serial_numbers() -> None:
    records = build_records([_page("page_000.html"), _page("page_059.html")], COLUMNS)
    result = sort_and_renumber(records, "Localbody Code", COLUMNS)
    codes = [record["Localbody Code"] for record in result]
    assert codes == sorted(codes)
    assert [record["Slno"] for record in result] == [str(number) for number in range(1, 41)]


def test_row_number_column_can_be_anywhere() -> None:
    columns = (
        ColumnSpec("Code", ColumnKind.CELL_TEXT, "Localbody Code", "{text}"),
        ColumnSpec("No", ColumnKind.ROW_NUMBER, None, None),
    )
    table = ParsedTable(
        headers=HEADERS, rows=(("1", "n", "M000002", "w"), ("2", "n", "C000001", "w"))
    )
    records = build_records([table], columns)
    assert sort_and_renumber(records, "Code", columns) == [
        {"Code": "C000001", "No": "1"},
        {"Code": "M000002", "No": "2"},
    ]


def test_no_records_sort_to_no_records() -> None:
    assert sort_and_renumber([], "Localbody Code", COLUMNS) == []
```

**Step 5. Change `src/lsg_scraper/processing/README.md`.** Only this edit. Replace the `records.py` bullet with this line, exactly:

```text
- `records.py`: the `Record` type, `RecordBuildError`, `build_records` and `sort_and_renumber`. Columns are found by header name on every page, and a page without a needed column stops the run. Sorting is plain text order of the sort column; records with equal values keep their page order.
```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `159 passed`.
- Check that the three files have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell**, so the message gets no hidden byte-order mark (M-004), and in the terminal so the hooks run. Use a here-document with the exact message in COMMIT: `git commit -F - <<'EOF'`, then the message lines, then `EOF`.

DO NOT:
- Do not change any file other than `src/lsg_scraper/processing/records.py`, `src/lsg_scraper/processing/README.md` and the new `tests/test_records.py`.
- Do not touch `parsing`, `validation`, `output`, `fetching` or any other package. Validation and output come in later prompts.
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- No `assert` in `src/`. Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `159 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 3 files changed: `src/lsg_scraper/processing/README.md`, `src/lsg_scraper/processing/records.py` and `tests/test_records.py`.
4. `uv run pytest tests/test_records.py -v`: 12 passed. Paste the list of test IDs.
5. `git hash-object tests/test_records.py`: prints `eb75b909da51f949ede515d95972ccf37d76832d`.
6. `git ls-files --eol src/lsg_scraper/processing/records.py src/lsg_scraper/processing/README.md tests/test_records.py`: all three show `i/lf`.
7. `git log -1 --format=%B | head -c 5` (in Git Bash): prints `feat(`. Then `git log --oneline -2`: your commit on top of `main`'s last commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s01_processing_records): build output records, sort and renumber

Columns are found by header name on every page; a missing column stops
the run. Values are placed into each column's template. Records are
sorted in plain text order, ties keep page order, and Slno is renumbered.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
