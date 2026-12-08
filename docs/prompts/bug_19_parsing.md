# Prompt bug_19_parsing: one space for whitespace inside cells, and a clean-text check (Issue #19)

| Field | Value |
| --- | --- |
| Prompt ID | `bug_19_parsing` |
| Issue | #19 (Medium, `parsing` with one check in `validation`) |
| Engineer | Engineer B (owner of `parsing` and `validation`), fresh session |
| Branch | `fix/19-parsing-whitespace`, from `main`, in its own worktree |
| Status | Ready (client decision O-45, 2026-12-08) |
| Written by | Manager, 2026-12-08 |
| Spec | `docs/REQUIREMENTS.md` v1.0, C-01 as changed by O-45, section 5 check 9 |

## Before you run this (client only)

1. Make sure the manager's PR that adds this prompt is merged, then run in PowerShell, one at a time:

   ```powershell
   git -C D:\Study\open_source\scrapper pull --ff-only origin main
   ```

   ```powershell
   git -C D:\Study\open_source\scrapper ls-files --error-unmatch docs/prompts/bug_19_parsing.md
   ```

   The second prints the path. (The two untracked files in `output/` from the first live run do not matter here; leave them until the fix is merged.)
2. Create the worktree:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b fix/19-parsing-whitespace D:\Study\open_source\scrapper_worktrees\bug_19_parsing main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\bug_19_parsing` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-08, not for the engineer)

On a throw-away clone of `main` (`b8fddd5`) in the manager's temporary folder: with only the test blocks applied, the two test files give `9 failed, 25 passed`; with every block applied, 326 tests, 4 of 4 PASS, every pre-commit hook Passed or Skipped. The fixed code then re-checked a copy of the client's saved live run (`cache/lsgkerala_websites/2026-12-08T12-58-27`, no download): every check passed, 1200 rows, counts B 152, C 6, D 14, G 941, M 87, no line break, tab or double space in any cell; against the live run's CSV exactly 14 rows differ, each only in the name, each by whitespace only (the 13 line breaks of the Issue and `Padiyoor  Grama Panchayat`, G130408, which held two spaces). This prompt was built from the trial files by script and replayed on a fresh clone: every block applies once and the six files hash to the values in VERIFY.

---

TASK: Fix Issue #19: turn every run of whitespace inside a table cell into one space, and add validation check 9, "Clean text", exactly as given below, and nothing else.

BACKGROUND:
- Issue #19: in the first live run, 14 of 1200 names held whitespace that a browser shows as one space: 13 a line break (for example `Kalikavu\r\n Block Panchayat`) and 1 two spaces (`Padiyoor  Grama Panchayat`). The parser kept it, because spec C-01 said to keep whitespace inside a cell, and no check looked at it. Nothing was committed.
- Client decision O-45: (1) a cell's text is its visible text with every run of whitespace (spaces, tabs, line breaks, non-breaking spaces) turned into one space and the ends trimmed: `" ".join(cell.get_text().split())`; (2) a new check, run last, refuses any record value with a line break, tab, non-breaking space or other whitespace than one space between words, a space at either end, or a control character (Unicode category `Cc`, such as NUL or DEL).
- Read `src/lsg_scraper/parsing/table_parser.py`, `src/lsg_scraper/validation/checks.py`, both package READMEs, and the two test files. All code and tests are given below, byte for byte; your job is to apply them in the right order, show the tests failing first, and check everything.
- No network access, ever. Do not run `lsg-scraper run` or start the UI.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\bug_19_parsing`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `fix/19-parsing-whitespace`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/bug_19_parsing.md` prints the path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `320 passed`.

**Step 2. Tests first.** Apply these replacements to the two test files, in this order. Each "Replace" text occurs exactly once in the file as it stands when you apply it; if one does not, stop and report. Copy the blocks exactly, including blank lines; keep LF line endings. In the test files, `\r`, `\n`, `\t`, `\x00`, `\x7f`, `\u00a0` and `\u2028` are written as these escape sequences (a backslash and letters), not as the characters themselves.

tests/test_table_parser.py, replacement 1. Replace:

```python

def test_outer_whitespace_removed_inner_kept() -> None:
    html = _page("<tr><td>\n  Adat  Grama\tPanchayat \n</td><td> 2 </td></tr>")
```

with:

```python

def test_whitespace_inside_a_cell_becomes_one_space() -> None:
    html = _page("<tr><td>\n  Adat  Grama\tPanchayat \n</td><td> 2 </td></tr>")
```

tests/test_table_parser.py, replacement 2. Replace:

```python
    html = _page("<tr><td>\n  Adat  Grama\tPanchayat \n</td><td> 2 </td></tr>")
    assert parse_table(html, "table.data").rows == (("Adat  Grama\tPanchayat", "2"),)

```

with:

```python
    html = _page("<tr><td>\n  Adat  Grama\tPanchayat \n</td><td> 2 </td></tr>")
    assert parse_table(html, "table.data").rows == (("Adat Grama Panchayat", "2"),)


def test_line_breaks_inside_names_become_one_space() -> None:
    # As on the live site (Issue #19): the HTML of these names holds a line break.
    html = _page(
        "<tr><td>Kalikavu\r\n Block Panchayat</td><td>Thrikkakara\n Municipality</td></tr>"
    )
    assert parse_table(html, "table.data").rows == (
        ("Kalikavu Block Panchayat", "Thrikkakara Municipality"),
    )


def test_non_breaking_spaces_become_plain_spaces() -> None:
    html = _page("<tr><td>Adat&nbsp;Grama\u00a0Panchayat</td><td>&nbsp;2&nbsp;</td></tr>")
    assert parse_table(html, "table.data").rows == (("Adat Grama Panchayat", "2"),)


def test_header_whitespace_becomes_one_space() -> None:
    head = "<tr><th>Localbody\r\n  Name</th><th> B </th></tr>"
    assert parse_table(_page("", head), "table.data").headers == ("Localbody Name", "B")

```

tests/test_checks.py, replacement 1. Replace:

```python
    "Required cells",
]
```

with:

```python
    "Required cells",
    "Clean text",
]
```

tests/test_checks.py, replacement 2. Replace:

```python
    assert _result(report, "Serial numbers").passed
```

with:

```python
    assert _result(report, "Serial numbers").passed


CLEAN_EXPECTED = "0 values with line breaks, tabs, control characters or extra spaces"


def _record(name: str, code: str = "G000001", website: str = "https://a.example/") -> Record:
    return {"Slno": "1", "Localbody Name": name, "Localbody Code": code, "Website": website}


def test_values_with_line_breaks_or_extra_spaces_are_named() -> None:
    records = [
        _record("Kalikavu\r\n Block Panchayat", code="B100200"),
        _record("Name  2", code="G000002", website="https://b.example/ "),
        _record("Name 3", code="G000003"),
    ]
    report = run_checks([], records, SMALL_CONFIG)
    assert _result(report, "Clean text") == CheckResult(
        "Clean text",
        False,
        CLEAN_EXPECTED,
        "3 values with line breaks, tabs, control characters or extra spaces",
        "Values: 'B100200' 'Localbody Name', 'G000002' 'Localbody Name', 'G000002' 'Website'",
    )


def test_tabs_odd_spaces_and_control_characters_are_not_clean() -> None:
    for bad in ("a\tb", "a\u00a0b", "a\x00b", "a\u2028b", " a", "a\x7f", ""):
        report = run_checks([], [_record(bad)], SMALL_CONFIG)
        assert _result(report, "Clean text").passed is (bad == ""), repr(bad)


def test_clean_values_pass() -> None:
    report = run_checks([], [_record("അടാട്ട് Grama Panchayat")], SMALL_CONFIG)
    assert _result(report, "Clean text") == CheckResult(
        "Clean text", True, CLEAN_EXPECTED, CLEAN_EXPECTED, ""
    )
```

Then run `uv run pytest tests/test_table_parser.py tests/test_checks.py -q`. It must show exactly `9 failed, 25 passed`: the four new parser tests, the two tests that list every check name, and the three new check tests fail. Paste the summary in the report. If the numbers differ, stop and report.

**Step 3. Fix the code.** Apply these replacements, in this order, the same way:

src/lsg_scraper/parsing/table_parser.py, replacement 1. Replace:

```python
def _cell_text(cell: Tag) -> str:
    """Return a cell's visible text with leading and trailing whitespace removed.

```

with:

```python
def _cell_text(cell: Tag) -> str:
    """Return a cell's visible text, with its whitespace as a browser shows it.

```

src/lsg_scraper/parsing/table_parser.py, replacement 2. Replace:

```python

    For a link this is the link's visible text, not its href. Whitespace
    inside the text is kept as it is (spec C-01).

```

with:

```python

    For a link this is the link's visible text, not its href. Every run of
    whitespace inside the text (spaces, tabs, line breaks, non-breaking
    spaces) becomes one space, and whitespace at both ends is removed (spec
    C-01, changed by client decision O-45). Some names on the live site hold
    a line break in their HTML, which a browser shows as one space.

```

src/lsg_scraper/parsing/table_parser.py, replacement 3. Replace:

```python
    """
    return cell.get_text().strip()

```

with:

```python
    """
    # str.split() without an argument splits on every kind of whitespace and
    # drops the empty parts, so joining with " " leaves single spaces only.
    return " ".join(cell.get_text().split())

```

src/lsg_scraper/parsing/table_parser.py, replacement 4. Replace:

```python

    A cell's text is its visible text with leading and trailing whitespace
    removed; whitespace inside the text is kept (spec C-01). For a link cell
    this is the link's visible text, not its href.

```

with:

```python

    A cell's text is its visible text, with every run of whitespace inside it
    turned into one space and whitespace at both ends removed (spec C-01,
    changed by client decision O-45). For a link cell this is the link's
    visible text, not its href.

```

src/lsg_scraper/validation/checks.py, replacement 1. Replace:

```python
import re
from collections import Counter
```

with:

```python
import re
import unicodedata
from collections import Counter
```

src/lsg_scraper/validation/checks.py, replacement 2. Replace:

```python

def run_checks(
```

with:

```python

def _is_clean_text(value: str) -> bool:
    """Tell whether a value has only single spaces and no control characters.

    Args:
        value: One value of a record.

    Returns:
        False if the value has a line break, a tab, a non-breaking space or
        any other kind of whitespace than one space between words, a space at
        either end, or a control character; True otherwise.
    """
    # str.split() splits on every kind of whitespace, so this is True only
    # when the words are separated by single plain spaces.
    if value != " ".join(value.split()):
        return False
    # Control characters that are not whitespace, such as NUL or DEL.
    return not any(unicodedata.category(character) == "Cc" for character in value)


def _check_clean_text(records: Sequence[Record], config: SiteConfig) -> CheckResult:
    """Check 9: no value has a line break, tab, other control character or extra spaces.

    Added by client decision O-45 after the first live run, where 13 names
    held a line break from the site's HTML.

    Args:
        records: The output records.
        config: The site settings.

    Returns:
        The result named "Clean text". A failed value is named by its
        record's code and its column.
    """
    code_column = config.validation.code_column
    bad_values = [
        f"{record[code_column]!r} {column!r}"
        for record in records
        for column, value in record.items()
        if not _is_clean_text(value)
    ]
    passed = not bad_values
    detail = "" if passed else f"Values: {_join_items(bad_values)}"
    what = "values with line breaks, tabs, control characters or extra spaces"
    return CheckResult("Clean text", passed, f"0 {what}", f"{len(bad_values)} {what}", detail)


def run_checks(
```

src/lsg_scraper/validation/checks.py, replacement 3. Replace:

```python
    8. "Required cells": no ``required_non_empty_headers`` cell is empty.

```

with:

```python
    8. "Required cells": no ``required_non_empty_headers`` cell is empty.
    9. "Clean text": no value has a line break, tab, other control character
       or extra spaces (client decision O-45).

```

src/lsg_scraper/validation/checks.py, replacement 4. Replace:

```python

    Checks 1 to 3 and 8 read the tables; checks 4 to 7 read the records.
    A failed check's detail names pages by number, counted from 1, and lists
```

with:

```python

    Checks 1 to 3 and 8 read the tables; checks 4 to 7 and 9 read the records.
    A failed check's detail names pages by number, counted from 1, and lists
```

src/lsg_scraper/validation/checks.py, replacement 5. Replace:

```python
        _check_required_cells(tables, config),
    ]
```

with:

```python
        _check_required_cells(tables, config),
        _check_clean_text(records, config),
    ]
```

src/lsg_scraper/parsing/README.md, replacement 1. Replace:

````markdown

- `table_parser.py`: `parse_table` (BeautifulSoup with `html.parser`), `ParsedTable`, `TableNotFoundError` and `TableShapeError`. The selector must match exactly one `<table>`. Headers come from the first `thead` row (`th` cells) and rows from the `tbody` rows (`td` cells). A row whose cell count differs from the header row stops the run.
````

with:

````markdown

- `table_parser.py`: `parse_table` (BeautifulSoup with `html.parser`), `ParsedTable`, `TableNotFoundError` and `TableShapeError`. The selector must match exactly one `<table>`. Headers come from the first `thead` row (`th` cells) and rows from the `tbody` rows (`td` cells). A row whose cell count differs from the header row stops the run. A cell's text is its visible text with every run of whitespace (spaces, tabs, line breaks, non-breaking spaces) turned into one space and the ends trimmed (spec C-01, changed by client decision O-45).
````

src/lsg_scraper/validation/README.md, replacement 1. Replace:

````markdown

- `checks.py`: `run_checks`, `CheckResult` and `ValidationReport`. Every check of spec section 5 runs, even after a failure, and gives one result with the expected and found values. Letter counts and unique columns give one result each. Pages are named by number, counted from 1.
````

with:

````markdown

- `checks.py`: `run_checks`, `CheckResult` and `ValidationReport`. Every check of spec section 5 runs, even after a failure, and gives one result with the expected and found values. Letter counts and unique columns give one result each. Pages are named by number, counted from 1. Check 9, "Clean text" (client decision O-45), refuses any value with a line break, tab, other control character or extra spaces.
````

**Step 4. Check and commit.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `326 passed`.
- Check LF line endings (`git ls-files --eol` after staging shows `i/lf` for the six files). `git add -A`, then `uv run pre-commit run --all-files`; every hook must be Passed or Skipped. If a hook changes a file, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell** (M-004), in the terminal so the hooks run: `git commit -F - <<'EOF'`, then the exact message from COMMIT, then `EOF`.

DO NOT:
- Do not change any file other than the six named above: `src/lsg_scraper/parsing/table_parser.py`, `src/lsg_scraper/validation/checks.py`, `src/lsg_scraper/parsing/README.md`, `src/lsg_scraper/validation/README.md`, `tests/test_table_parser.py`, `tests/test_checks.py`. Do not touch `docs/` (the manager updates the spec), `sites/`, `output/` or `cache/`.
- Do not change the given blocks, and do not add your own tests or improvements. Anything else you notice goes under "Noticed but not touched".
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- No `assert` in `src/`. Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches, or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website, do not run `lsg-scraper run` or `lsg-scraper recheck`, and do not start the UI. Re-checking the saved live run is the client's step after the merge.
- Do not write the client's email into any file or report. Do not add a `Co-Authored-By` line to the commit.

VERIFY (run each at the end and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `326 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly the six files above.
4. `git hash-object tests/test_table_parser.py tests/test_checks.py src/lsg_scraper/parsing/table_parser.py src/lsg_scraper/validation/checks.py src/lsg_scraper/parsing/README.md src/lsg_scraper/validation/README.md`: prints, in this order, `f940266f8869a6a71379b6335a9f46e37c41d8fd`, `dc2c6005971f4bf376b974880aaf6bcd9c35c384`, `9352694d214c1ce9812352f946deaa4e53902431`, `bddba2507dc2134af5d09d854d36ce3a750e3f9f`, `111a31e84831c3ae0e4a4b0333ebca519efdf277`, `b39f927cde338757afb3eb5b8b080a0cea3bff05`.
5. `git log --format='%h %s' main..HEAD`: exactly one commit; `git log -1 --format=%B | head -c 4` (in Git Bash) prints `fix(`.
6. `git status --short`: empty.

COMMIT (exact message):

```text
fix(bug_19_parsing): one space for whitespace inside cells (#19)

A cell's text now has every run of whitespace turned into one space,
as a browser shows it. New check 9, "Clean text", refuses any value with
a line break, tab, other control character or extra spaces.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Step 2: the pasted test summary showing the tests failing first.
3. Changes per file, in a line or two each.
4. VERIFY results 1 to 6, each with the pasted output.
5. Hooks that changed files, and which files.
6. Commit hash and branch.
7. Questions (anything unclear; nothing decided on your own).
8. Noticed but not touched.
