# Prompt s01_validation_checks: the hard checks before anything is written

| Field | Value |
| --- | --- |
| Prompt ID | `s01_validation_checks` |
| Sprint | 1, wave 3 (runs in parallel with `s01_output_files`) |
| Engineer | Engineer B |
| Branch | `feature/s01_validation_checks`, from `main`, in its own worktree |
| Status | Ready (O-20 accepted 2026-12-07) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, sections 5 and 7; client decision O-20 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create this engineer's own worktree, as in waves 1 and 2. The folder `D:\Study\open_source\scrapper_worktrees` no longer exists; this command creates it again, next to the project folder, so the engineer's copy is outside the project. Run in PowerShell:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s01_validation_checks D:\Study\open_source\scrapper_worktrees\s01_validation_checks main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s01_validation_checks` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

On a throw-away clone of `main` (`25a4ed6`) in the manager's temporary folder: baseline 195 passed. The test file below, with a trial implementation that follows Step 3, gave 15 new tests and 210 passed, 4 of 4 PASS (ruff check, ruff format, mypy strict, pytest). With `s01_output_files` also applied: 237 passed, 4 of 4 PASS. Ruff accepts the Arabic-Indic digit in the test (no RUF001). Pre-commit hooks were not run by the manager. The clone was not committed anywhere.

---

TASK: Implement `run_checks` in `src/lsg_scraper/validation/checks.py`, with the given test file and a README update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` sections 5 and 7, then `src/lsg_scraper/validation/checks.py`, `src/lsg_scraper/parsing/table_parser.py` (`ParsedTable`), `src/lsg_scraper/processing/records.py` (`Record`, `build_records`, `sort_and_renumber`), `src/lsg_scraper/config/models.py` (`TableSettings`, `ValidationSettings`) and the `[table]` and `[validation]` parts of `sites/lsgkerala_websites.toml`.
- `run_checks` gets the parsed table of every page (in page order) and the records built from them. It runs every check and returns one `CheckResult` per check. It never stops early and never raises for bad data: a failed check is a result with `passed=False`. The pipeline (Sprint 2) writes nothing unless `report.passed` is true, and the web UI shows each result's name, expected and found values, green or red.
- `run_checks` does not know page URLs. Pages are named by number, counted from 1. In Sprint 2 the pipeline turns a page number into the page URL and its saved HTML path.
- Another engineer is working at the same time in a different worktree on `output`. Do not touch any file outside the list in DO NOT.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in your earlier work. Small private helpers (one per check is a good shape) are welcome. Replace "Raises: NotImplementedError: Until Sprint 1." in the `run_checks` docstring with nothing (it raises nothing for bad data).
- No network access, ever.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\s01_validation_checks`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s01_validation_checks`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s01_validation_checks.md` prints that path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `195 passed`.

**Step 2. Do not create a branch.** The client already created `feature/s01_validation_checks` with the worktree. Stay on it.

**Step 3. Change `src/lsg_scraper/validation/checks.py`.** Keep `CheckResult`, `ValidationReport` and the `run_checks` signature unchanged. Follow these rules exactly; the tests in Step 4 check each one.

a. **Results and their order.** `run_checks` returns `ValidationReport(results=...)` with these results, in this order. The names, `expected` and `found` texts are exact. N below means the number in the text, written with `str(...)`.

   | # | Name | Passed when | `expected` | `found` |
   | --- | --- | --- | --- | --- |
   | 1 | `Header names` | every table's `headers` equals `config.table.expected_headers` (no tables: passes) | the expected headers joined by `", "` | the same text as `expected` when passed; else the headers of the first page that differs, joined by `", "` |
   | 2 | `Pages with rows` | no table has 0 rows | `0 empty pages` | `N empty pages` |
   | 3 | `Serial numbers` | see b | `1 to T`, where T is the number of rows in all tables together | `1 to T` when passed; else `A missing, B repeated, C out of range, D not a number` |
   | 4 | `Total rows` | `len(records)` equals `expected_total_rows` | `expected_total_rows` | `len(records)` |
   | 5 | `Count <letter>`, one result per `expected_prefix_counts` pair, in settings order | the number of records whose `code_column` value starts with the letter equals the expected count | the expected count | the found count |
   | 6 | `Code pattern` | every record's `code_column` value matches `code_pattern` with `re.fullmatch` | `0 codes that do not match` | `N codes that do not match` |
   | 7 | `Unique <column>`, one result per `unique_columns` name, in settings order | no value of that column appears in more than one record | `0 repeated values` | `N repeated values` (N = how many different values are repeated) |
   | 8 | `Required cells` | no cell under a `required_non_empty_headers` header is `""` | `0 empty cells` | `N empty cells` |

   For the real settings file this gives 12 results: checks 1 to 4, then `Count B`, `Count C`, `Count D`, `Count G`, `Count M`, then `Code pattern`, `Unique Localbody Code`, `Required cells`. Checks 4 to 7 read `records`; checks 1 to 3 and 8 read `tables`.

b. **Check 3, serial numbers.** Let T be the number of rows in all tables together. Go through the tables in page order; skip a table whose headers do not include `config.table.source_serial_header` (check 1 already fails for it, and its rows then show up as missing numbers). For each row, take the cell under that header:
   - If it fully matches `[0-9]+` (plain ASCII digits only; `str.isdigit` is wrong here because it also accepts digits of other scripts), it is the number `int(cell)`.
   - Otherwise it is "not a number"; keep `repr(cell)`.

   Then: "missing" = each number 1..T that was not found, in number order; "repeated" = each number found more than once, in number order; "out of range" = each number found that is not in 1..T, in number order. The check passes only when all four lists are empty.

c. **`detail` texts.** When a check passes, `detail` is `""`. When it fails:

   | Check | `detail` |
   | --- | --- |
   | 1 | `Pages with other headers: <page numbers>` |
   | 2 | `Empty pages: <page numbers>` |
   | 3 | the non-empty lists, in the order missing, repeated, out of range, not a number, each as `<Label>: <items>` with the labels `Missing`, `Repeated`, `Out of range`, `Not a number`, joined by `"; "` |
   | 4, 5 | `""` (the expected and found numbers say it all) |
   | 6 | `Codes that do not match <code_pattern>: <repr of each bad code>` |
   | 7 | `Repeated values: <repr of each repeated value, in first-seen order>` |
   | 8 | `Empty cells: page <p> row <r> <repr of the header>` for each empty cell, in page, then row, then `required_non_empty_headers` order (rows counted from 1 on each page) |

   Every list of items is joined by `", "`. A list longer than 10 items shows the first 10 and then ` and <k> more`, for example `1, 2, 3, 4, 5, 6, 7, 8, 9, 10 and 2 more`. Use one small private helper for this, with the 10 as a named module constant.

d. In check 8, a page that lacks one of the `required_non_empty_headers` is skipped for that header (check 1 already fails for it).

e. Update the module and `run_checks` docstrings so they describe these rules in a few plain lines, with accurate Args and Returns. Remove the `raise NotImplementedError` line. Keep the existing docstrings of `CheckResult` and `ValidationReport`.

**Step 4. Create `tests/test_checks.py`** with exactly this content (the manager ran it against a trial implementation). Do not change it. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and report. The file contains one Arabic-Indic digit (`٣`) on purpose; keep it, and save the file as UTF-8 with LF line endings.

```python
"""Tests for the hard checks of spec section 5."""

import dataclasses
from pathlib import Path

from lsg_scraper.config import SiteConfig, load_site_config
from lsg_scraper.parsing.table_parser import ParsedTable, parse_table
from lsg_scraper.processing.records import Record, build_records, sort_and_renumber
from lsg_scraper.validation.checks import CheckResult, ValidationReport, run_checks

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "lsgkerala_websites"
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
HEADERS = ("Slno", "Localbody Name", "Localbody Code", "Website")
REAL_NAMES = [
    "Header names",
    "Pages with rows",
    "Serial numbers",
    "Total rows",
    "Count B",
    "Count C",
    "Count D",
    "Count G",
    "Count M",
    "Code pattern",
    "Unique Localbody Code",
    "Required cells",
]


def _config(total: int, prefix_counts: dict[str, int]) -> SiteConfig:
    validation = dataclasses.replace(
        CONFIG.validation,
        expected_total_rows=total,
        expected_prefix_counts=tuple(prefix_counts.items()),
    )
    return dataclasses.replace(CONFIG, validation=validation)


# Expected values that fit page 0 of the sample pages (20 rows).
PAGE_0_CONFIG = _config(20, {"B": 2, "C": 0, "D": 1, "G": 16, "M": 1})
# Expected values that fit the small tables made by _table (codes G000001, G000002 ...).
SMALL_CONFIG = _config(3, {"G": 3})


def _page(file_name: str) -> ParsedTable:
    html = (FIXTURES_DIR / file_name).read_text(encoding="utf-8")
    return parse_table(html, CONFIG.table.selector)


def _records(tables: list[ParsedTable]) -> list[Record]:
    built = build_records(tables, CONFIG.columns)
    return sort_and_renumber(built, CONFIG.output.sort_by, CONFIG.columns)


def _table(*serials: str, first_code: int = 1) -> ParsedTable:
    rows = tuple(
        (serial, f"Name {index}", f"G{index:06d}", f"site{index}.example")
        for index, serial in enumerate(serials, start=first_code)
    )
    return ParsedTable(headers=HEADERS, rows=rows)


def _result(report: ValidationReport, name: str) -> CheckResult:
    matches = [result for result in report.results if result.name == name]
    assert len(matches) == 1, f"expected exactly one result named {name!r}"
    return matches[0]


def test_real_page_passes_every_check() -> None:
    tables = [_page("page_000.html")]
    report = run_checks(tables, _records(tables), PAGE_0_CONFIG)
    assert [result.name for result in report.results] == REAL_NAMES
    assert report.passed
    assert all(result.detail == "" for result in report.results)


def test_counts_show_expected_and_found() -> None:
    tables = [_page("page_000.html")]
    report = run_checks(tables, _records(tables), CONFIG)
    assert not report.passed
    assert _result(report, "Total rows") == CheckResult("Total rows", False, "1200", "20", "")
    assert _result(report, "Count G") == CheckResult("Count G", False, "941", "16", "")
    assert _result(report, "Count C") == CheckResult("Count C", False, "6", "0", "")


def test_every_check_runs_even_after_a_failure() -> None:
    tables = [_page("page_000.html"), _page("page_059.html")]
    report = run_checks(tables, _records(tables), CONFIG)
    assert [result.name for result in report.results] == REAL_NAMES
    assert _result(report, "Header names").passed
    assert _result(report, "Code pattern").passed
    assert not _result(report, "Serial numbers").passed


def test_small_tables_pass() -> None:
    tables = [_table("1", "2"), _table("3", first_code=3)]
    report = run_checks(tables, _records(tables), SMALL_CONFIG)
    assert report.passed
    assert _result(report, "Serial numbers") == CheckResult(
        "Serial numbers", True, "1 to 3", "1 to 3", ""
    )


def test_wrong_headers_name_the_page() -> None:
    good = _table("1")
    bad = ParsedTable(("Slno", "Name", "Localbody Code", "Website"), (("2", "N", "G000002", "w"),))
    report = run_checks([good, bad], [], SMALL_CONFIG)
    result = _result(report, "Header names")
    assert not result.passed
    assert result.expected == "Slno, Localbody Name, Localbody Code, Website"
    assert result.found == "Slno, Name, Localbody Code, Website"
    assert result.detail == "Pages with other headers: 2"


def test_empty_page_is_named() -> None:
    report = run_checks([_table("1"), _table(), _table("2")], [], SMALL_CONFIG)
    assert _result(report, "Pages with rows") == CheckResult(
        "Pages with rows", False, "0 empty pages", "1 empty pages", "Empty pages: 2"
    )


def test_missing_and_repeated_serial_numbers() -> None:
    report = run_checks([_table("1", "2"), _table("2")], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert not result.passed
    assert result.expected == "1 to 3"
    assert result.found == "1 missing, 1 repeated, 0 out of range, 0 not a number"
    assert result.detail == "Missing: 3; Repeated: 2"


def test_serial_numbers_out_of_range_or_not_numbers() -> None:
    report = run_checks([_table("1", "7", "x", "٣")], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert result.found == "3 missing, 0 repeated, 1 out of range, 2 not a number"
    assert result.detail == "Missing: 2, 3, 4; Out of range: 7; Not a number: 'x', '٣'"


def test_serial_numbers_of_a_page_without_the_header_count_as_missing() -> None:
    no_serial = ParsedTable(("Localbody Name", "Localbody Code", "Website"), (("N", "G1", "w"),))
    report = run_checks([_table("1"), no_serial], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert not result.passed
    assert result.detail == "Missing: 2"


def test_bad_codes_are_listed() -> None:
    records = [
        {"Slno": "1", "Localbody Name": "a", "Localbody Code": "G000001", "Website": "w"},
        {"Slno": "2", "Localbody Name": "b", "Localbody Code": "X000002", "Website": "w"},
        {"Slno": "3", "Localbody Name": "c", "Localbody Code": "G00003", "Website": "w"},
    ]
    report = run_checks([], records, SMALL_CONFIG)
    result = _result(report, "Code pattern")
    assert not result.passed
    assert result.found == "2 codes that do not match"
    assert result.detail == "Codes that do not match ^[BCDGM][0-9]{6}$: 'X000002', 'G00003'"


def test_code_with_a_trailing_newline_does_not_match() -> None:
    records = [{"Slno": "1", "Localbody Name": "a", "Localbody Code": "G000001\n", "Website": "w"}]
    report = run_checks([], records, SMALL_CONFIG)
    assert not _result(report, "Code pattern").passed


def test_repeated_codes_are_listed() -> None:
    tables = [_table("1", "2", "3")]
    records = _records(tables)
    records[2]["Localbody Code"] = records[0]["Localbody Code"]
    report = run_checks(tables, records, SMALL_CONFIG)
    assert _result(report, "Unique Localbody Code") == CheckResult(
        "Unique Localbody Code",
        False,
        "0 repeated values",
        "1 repeated values",
        "Repeated values: 'G000001'",
    )


def test_empty_required_cells_are_named() -> None:
    table = ParsedTable(
        HEADERS,
        (
            ("1", "Name 1", "G000001", "site1.example"),
            ("2", "", "G000002", ""),
            ("3", "Name 3", "G000003", "site3.example"),
        ),
    )
    report = run_checks([table], _records([table]), SMALL_CONFIG)
    assert _result(report, "Required cells") == CheckResult(
        "Required cells",
        False,
        "0 empty cells",
        "2 empty cells",
        "Empty cells: page 1 row 2 'Localbody Name', page 1 row 2 'Website'",
    )


def test_long_lists_are_shortened() -> None:
    report = run_checks([_table(*[str(n) for n in range(13, 25)])], [], SMALL_CONFIG)
    result = _result(report, "Serial numbers")
    assert result.detail == (
        "Missing: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 and 2 more; "
        "Out of range: 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 and 2 more"
    )


def test_no_pages_and_no_records() -> None:
    report = run_checks([], [], SMALL_CONFIG)
    assert not report.passed
    assert _result(report, "Total rows").found == "0"
    assert _result(report, "Serial numbers").passed
```

**Step 5. Change `src/lsg_scraper/validation/README.md`.** Only this edit. Replace the `checks.py` bullet with this line, exactly:

```text
- `checks.py`: `run_checks`, `CheckResult` and `ValidationReport`. Every check of spec section 5 runs, even after a failure, and gives one result with the expected and found values. Letter counts and unique columns give one result each. Pages are named by number, counted from 1.
```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `210 passed`.
- Check that the three files have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell**, so the message gets no hidden byte-order mark (M-004), and in the terminal so the hooks run. Use a here-document with the exact message in COMMIT: `git commit -F - <<'EOF'`, then the message lines, then `EOF`.

DO NOT:
- Do not change any file other than `src/lsg_scraper/validation/checks.py`, `src/lsg_scraper/validation/README.md` and the new `tests/test_checks.py`.
- Do not touch `parsing`, `processing`, `output`, `fetching`, `pipeline` or any other package. Do not change `CheckResult` or `ValidationReport`.
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- No `assert` in `src/`. Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `210 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly 3 files changed: `src/lsg_scraper/validation/README.md`, `src/lsg_scraper/validation/checks.py` and `tests/test_checks.py`.
4. `uv run pytest tests/test_checks.py -v`: 15 passed. Paste the list of test IDs.
5. `git hash-object tests/test_checks.py`: prints `d53d5572ebe0389dbd1b4ac31539f551307d3584`.
6. `git ls-files --eol src/lsg_scraper/validation/checks.py src/lsg_scraper/validation/README.md tests/test_checks.py`: all three show `i/lf`.
7. `git log -1 --format=%B | head -c 5` (in Git Bash): prints `feat(`. Then `git log --oneline -2`: your commit on top of `main`'s last commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s01_validation_checks): run every hard check and report each result

All checks of spec section 5 run, even after a failure, and each gives
its expected and found values. Letter counts and unique columns give one
result each. Failed checks name pages by number and list what is wrong.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
