# Prompt s00_config_checks_3: two more output checks (O-09, O-10)

| Field | Value |
| --- | --- |
| Prompt ID | `s00_config_checks_3` |
| Sprint | 0 (follow-up, before Sprint 1) |
| Engineer | Engineer A |
| Branch | `feature/s00_config_checks_3`, from `main` |
| Status | Ready |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0; client decisions O-09 and O-10 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main` and the tree is clean (`git status --short` prints nothing).
2. Open a new Claude Code session with `D:\Study\open_source\scrapper` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

The manager applied the code and tests below to a throw-away copy of `main` (`67e0b9e`) in the manager's temporary folder, outside the repository, and ran the checks there. Baseline: 4 of 4 PASS, 90 passed. After the changes: 4 of 4 PASS (ruff check, ruff format, mypy, pytest), 109 passed. The `-k "rule_23 or rule_24"` filter selects exactly the 19 new tests and no existing test. The text `starting with a letter or digit.` appears exactly twice in `sites/README.md`. The copy was not committed anywhere.

---

TASK: Add two checks (rules 23 and 24) to the site settings loader, with tests and a short doc update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` (the approved specification), then `src/lsg_scraper/config/loader.py` and `tests/test_config_loader.py`. You added rules 20 to 22 in `s00_config_checks_2` (commit `a0448bb`). This prompt adds two items you listed under "Noticed but not touched" that the client approved:
  - **Rule 23 (O-09):** no folder in `output.directory` may be a Windows device name, for example `con` or `data/nul`. Writing there would fail on Windows. As in rule 21, Windows looks only at the part before the first dot, and it also ignores spaces at the end of that part.
  - **Rule 24 (O-10):** the CSV and ledger file names must end with a letter or digit. Windows drops a trailing dot, so `x.csv.` would be the same file as `x.csv`, and rule 22 would not see it.
- The client decided not to change O-11 (rule 22 compares file names only, because both files always share one folder).
- The client is learning Python and will read this code. Keep the comments given below.
- No network access, ever. Do not open, fetch or test against `lsgkerala.gov.in` or any other live site.

DO EXACTLY THIS:

**Step 1. Check the starting state.** Stop and report, changing nothing, if any item differs.
- `git branch --show-current` prints `main`.
- `git status --short` prints nothing.
- `git log -1 --format=%s` starts with `docs(manager): add s00_config_checks_3 prompt`.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `90 passed`.

**Step 2. Create the branch.** Run `git switch -c feature/s00_config_checks_3`.

**Step 3. Change `src/lsg_scraper/config/loader.py`, in `_check_output_paths` only.** The manager checked the code below against the project's ruff, format and mypy settings.

a. Change the docstring to exactly:

   ```python
       """Rules 19 and 21 to 24: a safe relative output folder and safe, different file names."""
   ```

b. **Rule 23.** Directly after the existing `".." in directory_path.parts` check (and its `raise`), and before `file_names = {`, add exactly:

   ```python
       # Rule 23: no folder in the path may be a Windows device name, for example
       # "con" or "data/nul". As in rule 21, Windows looks only at the part before
       # the first dot, and it also ignores spaces at the end of that part.
       for part in directory_path.parts:
           base_name = part.split(".", 1)[0].rstrip(" ")
           if base_name.upper() in _WINDOWS_RESERVED_NAMES:
               raise ConfigError(
                   path,
                   "output.directory",
                   f"{part!r} in {directory!r} is a reserved device name on Windows; "
                   "choose another folder name",
               )
   ```

c. **Rule 24.** Inside the file-name loop, directly after the rule 19 check (the `raise` that ends with `found {name!r}",` and `)`), and before the `# Rule 21:` comment, add exactly:

   ```python
           # Rule 24: Windows drops a dot at the end of a file name, so "x.csv."
           # would be the same file as "x.csv". Rule 19 allows only ASCII
           # characters, so isalnum() here means an ASCII letter or digit.
           if not name[-1].isalnum():
               raise ConfigError(path, key, f"must end with a letter or digit, found {name!r}")
   ```

d. Change nothing else. Rules 1 to 22, their messages and their order stay as they are.

**Step 4. Change `tests/test_config_loader.py`.** Add exactly the code below directly after `test_rule_22_file_names_must_differ` (after its last line, `_expect_error(path, "output.ledger_file_name")`), and before the `# find_site_config` section. Keep two blank lines between top-level items, as ruff format wants. Do not change or remove any existing test.

```python
_RULE_23_REFUSED = ["con", "CON", "data/nul", "com1.d/output", "data/lpt9", "prn /data"]


@pytest.mark.parametrize("directory", _RULE_23_REFUSED, ids=_RULE_23_REFUSED)
def test_rule_23_reserved_device_names_in_directory_are_refused(
    tmp_path: Path, directory: str
) -> None:
    path = _write_modified(tmp_path, 'directory = "output"', f'directory = "{directory}"')
    error = _expect_error(path, "output.directory")
    assert "reserved" in str(error)


_RULE_23_ACCEPTED = ["console", "data/com10", "nullable/output", "contacts/data", "."]


@pytest.mark.parametrize("directory", _RULE_23_ACCEPTED, ids=_RULE_23_ACCEPTED)
def test_rule_23_similar_directory_names_are_accepted(tmp_path: Path, directory: str) -> None:
    path = _write_modified(tmp_path, 'directory = "output"', f'directory = "{directory}"')
    assert load_site_config(path).output.directory == directory


_RULE_24_REFUSED = [
    ("csv_file_name", _CSV_LINE, "x.csv."),
    ("csv_file_name", _CSV_LINE, "x.csv-"),
    ("csv_file_name", _CSV_LINE, "x.csv_"),
    ("csv_file_name", _CSV_LINE, "data."),
    ("ledger_file_name", _LEDGER_LINE, "ledger.csv."),
]


@pytest.mark.parametrize(
    ("key", "old_line", "new_value"),
    _RULE_24_REFUSED,
    ids=[new_value for _, _, new_value in _RULE_24_REFUSED],
)
def test_rule_24_file_names_must_end_with_letter_or_digit(
    tmp_path: Path, key: str, old_line: str, new_value: str
) -> None:
    path = _write_modified(tmp_path, old_line, f'{key} = "{new_value}"')
    error = _expect_error(path, f"output.{key}")
    assert "end with" in str(error)


_RULE_24_ACCEPTED = ["x.csv", "data2", "a"]


@pytest.mark.parametrize("value", _RULE_24_ACCEPTED, ids=_RULE_24_ACCEPTED)
def test_rule_24_names_ending_with_letter_or_digit_are_accepted(tmp_path: Path, value: str) -> None:
    path = _write_modified(tmp_path, _CSV_LINE, f'csv_file_name = "{value}"')
    assert load_site_config(path).output.csv_file_name == value
```

   That is 19 new test cases: 6, 5, 5 and 3. The `"."` case in `_RULE_23_ACCEPTED` records the client's O-08 decision (`directory = "."` stays accepted).

**Step 5. Change `sites/README.md`.** Only these edits, in the `[output]` table. Copy the text between the fences exactly, backticks included.
- At the end of the `directory` meaning cell (after `must not contain `..`.`), add a space and then:

  ```text
  No folder in the path may be a Windows device name such as `con` or `nul`.
  ```

- In the `csv_file_name` and `ledger_file_name` meaning cells, replace `starting with a letter or digit.` with `starting and ending with a letter or digit.` The old text appears exactly twice in the file, once in each of these two cells.

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `109 passed`.
- Check that `loader.py`, `test_config_loader.py` and `sites/README.md` have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit in the terminal, so the hooks run, with the exact message in COMMIT.

DO NOT:
- Do not change any file other than `src/lsg_scraper/config/loader.py`, `tests/test_config_loader.py` and `sites/README.md`.
- Do not change rules 1 to 22, their messages or their order. Do not rename or refactor existing code, and do not move the rule 21 code into a shared helper with rule 23.
- Do not change `sites/lsgkerala_websites.toml`, `docs/`, `RESUME_HERE.md` or anything in `src/lsg_scraper/output/`.
- Do not add other checks (for example trailing dots or spaces in folder names). If you think one is needed, list it under "Noticed but not touched".
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, delete branches or create any other branch.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `109 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 3 files changed: `sites/README.md`, `src/lsg_scraper/config/loader.py` and `tests/test_config_loader.py`.
4. `uv run pytest tests/test_config_loader.py -k "rule_23 or rule_24" -v`: 19 passed. Paste the list of test IDs.
5. `uv run python -c "from pathlib import Path; from lsg_scraper.config import load_site_config; print(load_site_config(Path('sites/lsgkerala_websites.toml')).output.directory)"`: prints `output`.
6. `git ls-files --eol src/lsg_scraper/config/loader.py tests/test_config_loader.py sites/README.md`: all three show `i/lf`.
7. `git log --oneline -2`: your commit on top of the manager's prompt commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s00_config_checks_3): check device names in output folder and file name endings

Rule 23: no folder in output.directory is a Windows device name (O-09).
Rule 24: CSV and ledger file names end with a letter or digit (O-10).
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
