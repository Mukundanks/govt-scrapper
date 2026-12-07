# Prompt s01_parsing_table: turn the data table into headers and rows

| Field | Value |
| --- | --- |
| Prompt ID | `s01_parsing_table` |
| Sprint | 1, wave 1 (runs in parallel with `s01_fetching_http_client`) |
| Engineer | Engineer B |
| Branch | `feature/s01_parsing_table`, from `main`, in its own worktree |
| Status | Ready (after the client accepts O-16) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, sections 3, 4.1 (C-01) and 5; client decision O-16 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create this engineer's own working folder. It is a git worktree: a second copy of the project, on its own branch, that shares the same history. It lives next to the project folder, not inside it, so the two engineers working at the same time never touch each other's files, and the main folder stays on `main` for you and the manager. Run in PowerShell:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s01_parsing_table D:\Study\open_source\scrapper_worktrees\s01_parsing_table main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s01_parsing_table` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

On a throw-away copy of `main` (`6ca3e03`) in the manager's temporary folder, outside the repository: baseline 4 of 4 PASS, 109 passed. The test file below, with a trial implementation that follows the rules in Step 3, gave 13 passed, ruff check and ruff format clean, mypy strict clean (BeautifulSoup 4.15.0 ships its own types). The `:scope > ...` selectors work with the installed soupsieve 4.1.4. The sample page has 4 `<table>` elements, and `table.responsive-enabled` matches exactly one. With `s01_fetching_http_client` also applied, the full suite gave 147 passed. The copy was not committed anywhere.

---

TASK: Implement `parse_table` in `src/lsg_scraper/parsing/table_parser.py`, with the given test file and a short README update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` sections 3, 4.1 and 5, then `src/lsg_scraper/parsing/table_parser.py` and `tests/fixtures/lsgkerala_websites/page_000.html` (search for `responsive-enabled` to see the data table).
- The data table has a `<thead>` with one row of `<th>` cells, and a `<tbody>` with one `<tr>` of `<td>` cells per local body. The Website cell holds a link; its visible text is the host name. The page also has 3 layout tables, so the selector names the class.
- The client's rule is "do not write wrong data and it is a must". If the table is not as expected, the parser must stop with a clear error, never guess.
- Another engineer is working at the same time in a different worktree on `fetching`. Do not touch any file outside the list in DO NOT.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in `src/lsg_scraper/config/loader.py`. A small private helper (for example one that returns a cell's text) is welcome.
- No network access, ever. Tests use the saved sample pages and small HTML strings.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in the worktree folder `D:\Study\open_source\scrapper_worktrees\s01_parsing_table`. Run `uv sync` first (this folder needs its own `.venv`). Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s01_parsing_table`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s01_parsing_table.md` prints that path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `109 passed`.

**Step 2. Do not create a branch.** The client already created `feature/s01_parsing_table` with the worktree. Stay on it.

**Step 3. Change `src/lsg_scraper/parsing/table_parser.py`.** Keep `ParsedTable`, `TableNotFoundError` and the `parse_table` signature. Follow these rules exactly; the tests in Step 4 check each one.

a. Change the docstring of `TableNotFoundError` to `"""The page does not have exactly one table that matches the table selector."""`.

b. Directly after `TableNotFoundError`, add a new exception class `TableShapeError(Exception)` with the docstring `"""The table has no header row, or a data row does not match the header."""`.

c. `parse_table(html, table_selector)`:
   1. Parse with `BeautifulSoup(html, "html.parser")` (not `lxml`).
   2. `matches = soup.select(table_selector)`. If there is not exactly one match, raise `TableNotFoundError` with a message that gives the selector and the number of matches found (O-16).
   3. If the one match is not a `<table>` element (its `.name` is not `"table"`), raise `TableNotFoundError` saying what element it is.
   4. Header: the first row found with `table.select(":scope > thead > tr")`. If there is none, raise `TableShapeError` saying the table has no header row. The headers are the texts of that row's `:scope > th` cells, in order.
   5. Rows: every row found with `table.select(":scope > tbody > tr")`, in page order. Each row's values are the texts of its `:scope > td` cells, in order. The `:scope >` part makes sure rows of a table nested inside a cell are not counted.
   6. If a row has a different number of cells than there are headers, raise `TableShapeError` with the row's number (counting from 1), its cell count and the header count (O-16).
   7. A cell's text is `cell.get_text().strip()`: its visible text (for a link, the link text, not the `href`), with leading and trailing whitespace removed and whitespace inside kept (spec C-01).
   8. Return `ParsedTable(headers=..., rows=...)` with tuples. An empty `<tbody>` gives `rows == ()`; that is not an error here (validation check 2 reports it).

d. Update the `parse_table` docstring so it describes these rules in a few plain lines, and change its Raises section to:

   ```text
   Raises:
       TableNotFoundError: If not exactly one element matches ``table_selector``,
           or the match is not a ``<table>``.
       TableShapeError: If the table has no header row, or a data row has a
           different number of cells than the header row.
   ```

   Remove the `raise NotImplementedError`.

**Step 4. Create `tests/test_table_parser.py`** with exactly this content (the manager ran it against a trial implementation; see "Manager pre-flight" in the prompt file). Do not change it. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and report.

```python
"""Tests for turning a page's data table into headers and rows."""

from pathlib import Path

import pytest

from lsg_scraper.parsing.table_parser import (
    TableNotFoundError,
    TableShapeError,
    parse_table,
)

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "lsgkerala_websites"
SELECTOR = "table.responsive-enabled"
HEADERS = ("Slno", "Localbody Name", "Localbody Code", "Website")


def _fixture(file_name: str) -> str:
    return (FIXTURES_DIR / file_name).read_text(encoding="utf-8")


def _page(body_rows: str, head: str = "<tr><th>A</th><th>B</th></tr>") -> str:
    """Build a small page with one data table and one layout table."""
    return (
        "<html><body><table><tr><td>layout</td></tr></table>"
        f'<table class="data"><thead>{head}</thead><tbody>{body_rows}</tbody></table>'
        "</body></html>"
    )


def test_page_000_headers_and_rows() -> None:
    table = parse_table(_fixture("page_000.html"), SELECTOR)
    assert table.headers == HEADERS
    assert len(table.rows) == 20
    assert table.rows[0] == (
        "1",
        "Adat Grama Panchayat",
        "G080601",
        "adatpanchayat.lsgkerala.gov.in",
    )
    assert table.rows[19][0] == "20"


def test_page_059_serial_numbers() -> None:
    table = parse_table(_fixture("page_059.html"), SELECTOR)
    assert table.headers == HEADERS
    assert [row[0] for row in table.rows] == [str(number) for number in range(1181, 1201)]


def test_link_cell_gives_visible_text_not_href() -> None:
    html = _page('<tr><td>1</td><td><a href="http://x.example/">x.example</a></td></tr>')
    assert parse_table(html, "table.data").rows == (("1", "x.example"),)


def test_outer_whitespace_removed_inner_kept() -> None:
    html = _page("<tr><td>\n  Adat  Grama\tPanchayat \n</td><td> 2 </td></tr>")
    assert parse_table(html, "table.data").rows == (("Adat  Grama\tPanchayat", "2"),)


def test_non_ascii_text_is_kept() -> None:
    html = _page("<tr><td>അടാട്ട്</td><td>G080601</td></tr>")
    assert parse_table(html, "table.data").rows == (("അടാട്ട്", "G080601"),)


def test_no_matching_table_raises() -> None:
    with pytest.raises(TableNotFoundError):
        parse_table(_fixture("page_000.html"), "table.missing")


def test_more_than_one_matching_table_raises() -> None:
    # The sample page has 4 tables: 3 for layout and 1 for data.
    with pytest.raises(TableNotFoundError) as caught:
        parse_table(_fixture("page_000.html"), "table")
    assert "4" in str(caught.value)


def test_selector_matching_a_non_table_raises() -> None:
    with pytest.raises(TableNotFoundError):
        parse_table(_fixture("page_000.html"), "li.pager__item--next")


@pytest.mark.parametrize(
    "row",
    ["<tr><td>1</td></tr>", "<tr><td>1</td><td>2</td><td>3</td></tr>"],
    ids=["too-few", "too-many"],
)
def test_row_with_wrong_cell_count_raises(row: str) -> None:
    with pytest.raises(TableShapeError):
        parse_table(_page(row), "table.data")


def test_empty_tbody_gives_no_rows() -> None:
    table = parse_table(_page(""), "table.data")
    assert table.headers == ("A", "B")
    assert table.rows == ()


def test_nested_table_rows_are_not_counted() -> None:
    inner = "<table><thead><tr><th>X</th></tr></thead><tbody><tr><td>in</td></tr></tbody></table>"
    html = _page(f"<tr><td>1</td><td>{inner}</td></tr>")
    table = parse_table(html, "table.data")
    assert len(table.rows) == 1
    assert table.rows[0][0] == "1"


def test_table_without_header_row_raises() -> None:
    html = '<table class="data"><tbody><tr><td>1</td></tr></tbody></table>'
    with pytest.raises(TableShapeError):
        parse_table(html, "table.data")
```

**Step 5. Change `src/lsg_scraper/parsing/README.md`.** Only this edit. Replace the `table_parser.py` bullet with this line, exactly:

```text
- `table_parser.py`: `parse_table` (BeautifulSoup with `html.parser`), `ParsedTable`, `TableNotFoundError` and `TableShapeError`. The selector must match exactly one `<table>`. Headers come from the first `thead` row (`th` cells) and rows from the `tbody` rows (`td` cells). A row whose cell count differs from the header row stops the run.
```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `122 passed`.
- Check that the three files have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit in the terminal, so the hooks run, with the exact message in COMMIT.

DO NOT:
- Do not change any file other than `src/lsg_scraper/parsing/table_parser.py`, `src/lsg_scraper/parsing/README.md` and the new `tests/test_table_parser.py`.
- Do not touch `processing`, `validation`, `output` or any other package. They come in later prompts.
- Do not change or re-save anything under `tests/fixtures/` (a test checks their SHA-256).
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. Do not use `lxml`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, delete branches or create any other branch or worktree.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `122 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 3 files changed: `src/lsg_scraper/parsing/README.md`, `src/lsg_scraper/parsing/table_parser.py` and `tests/test_table_parser.py`.
4. `uv run pytest tests/test_table_parser.py -v`: 13 passed. Paste the list of test IDs.
5. `git hash-object tests/test_table_parser.py`: prints `472134618d3d6f0245a7d033682600482b055b46` (this proves the file is exactly the one in Step 4, with LF line endings and one newline at the end).
6. `git ls-files --eol src/lsg_scraper/parsing/table_parser.py src/lsg_scraper/parsing/README.md tests/test_table_parser.py`: all three show `i/lf`.
7. `git log --oneline -2`: your commit on top of `main`'s last commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s01_parsing_table): parse the data table into headers and rows

The selector must match exactly one table. Headers come from the first
thead row, rows from tbody. Cell text is stripped at the ends only.
A missing header row or a row with the wrong cell count stops the run.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
