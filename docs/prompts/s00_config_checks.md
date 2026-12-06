# Prompt s00_config_checks: three more settings-file checks (O-03, O-04)

| Field | Value |
| --- | --- |
| Prompt ID | `s00_config_checks` |
| Sprint | 0 (follow-up, before Sprint 1) |
| Engineer | Engineer A |
| Branch | `feature/s00_config_checks`, from `main` |
| Status | Ready |
| Written by | Manager, 2026-12-06 |
| Spec | `docs/REQUIREMENTS.md` v1.0; client decisions O-03 and O-04 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main` and the tree is clean (`git status --short` prints nothing).
2. Open a new Claude Code session with `D:\Study\open_source\scrapper` as its working folder, and paste everything below the line.

---

TASK: Add three checks (rules 17, 18 and 19) to the site settings loader, with tests and a short doc update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` (the approved specification), then `src/lsg_scraper/config/loader.py` and `tests/test_config_loader.py`. You wrote these in Sprint 0 (commit `236ad6c`).
- The loader has 16 numbered rules today. The client approved three more:
  - **Rule 17 (O-03):** `[site] id` must equal the settings file's name without `.toml`. `sites/README.md` already says this, but nothing checks it.
  - **Rule 18 (O-04):** every change type in `[output.ledger_tracked_columns]` must be well formed and must not be one of the built-in ledger change types.
  - **Rule 19 (O-04):** `output.directory` must be a relative path that stays inside the project, and `output.csv_file_name` and `output.ledger_file_name` must be plain file names.
- Why: settings files are meant to be copied and edited by the public (spec section 9). These rules stop a typo or a bad path from writing files to the wrong place or mixing up ledger lines.
- **Rule 17 affects the existing tests.** `_write_modified` in `tests/test_config_loader.py` writes its copies to `modified.toml`. With rule 17, every copy would fail at `site.id` before reaching the rule it tests. Step 4 changes the helper to use the real file name.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in the rest of `loader.py`.
- No network access, ever. Do not open, fetch or test against `lsgkerala.gov.in` or any other live site.

DO EXACTLY THIS:

**Step 1. Check the starting state.** Stop and report, changing nothing, if any item differs.
- `git branch --show-current` prints `main`.
- `git status --short` prints nothing.
- `git log -1 --format=%s` starts with `docs(manager): add s00_config_checks prompt`.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `52 passed`.

**Step 2. Create the branch.** Run `git switch -c feature/s00_config_checks`.

**Step 3. Change `src/lsg_scraper/config/loader.py`.** Only these changes:

a. **Imports and constants.**
   - Change `from pathlib import Path` to `from pathlib import Path, PureWindowsPath`.
   - Below `_PREFIX_PATTERN`, add `_FILE_NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")` with a one-line comment: a plain file name starts with a letter or digit and has no folder separators or spaces.
   - Below `_TEMPLATE_FIELD`, add this public constant, with the comment shown:

     ```python
     # Ledger change types that do not depend on a column. Must equal the values
     # of lsg_scraper.output.ledger.ChangeType. config may not import output
     # (spec section 10), so a test checks that the two lists match.
     RESERVED_CHANGE_TYPES: frozenset[str] = frozenset(
         {"initial_load", "added", "removed", "no_changes"}
     )
     ```

   Do not add it to `config/__init__.py` or `__all__`.

b. **Rule 17, in `_check_site`.**
   - Change the docstring to `"""Rules 1 and 17: the site id is safe and matches the file name."""`.
   - After the rule 1 check, add a rule 17 check. If `config.site.id != config.source_path.stem`, raise `ConfigError(config.source_path, "site.id", f"must match the file name {config.source_path.stem!r}, found {config.site.id!r}")`.

c. **Rule 18, a new function `_check_change_types(config: SiteConfig) -> None`**, placed after `_check_output`, with docstring `"""Rule 18: ledger change types are well formed and not built-in names."""`. For each `(column_name, change_type)` in `config.output.ledger_tracked_columns`, in file order, with key `f"output.ledger_tracked_columns.{column_name}"`:
   - If `_IDENTIFIER_PATTERN.fullmatch(change_type)` fails, raise with problem `f"change type must use only a-z, 0-9 and _, found {change_type!r}"`.
   - Otherwise, if `change_type in RESERVED_CHANGE_TYPES`, raise with problem `f"change type {change_type!r} is a built-in ledger change type; choose another name"`.

d. **Rule 19, a new function `_check_output_paths(config: SiteConfig) -> None`**, placed after `_check_change_types`, with docstring `"""Rule 19: the output folder is relative and the file names are plain."""`.
   - For `output.directory`, with key `"output.directory"`, check in this order:
     1. If `directory.strip() == ""`, problem `"must not be empty"`.
     2. Build `PureWindowsPath(directory)`, with a comment: it understands both `/` and `\` and drive letters, so the check gives the same answer on Windows and Linux. If its `.drive` or `.root` is non-empty, problem `f"must be a relative path (no drive letter, no leading / or \\), found {directory!r}"`.
     3. If `".."` is in its `.parts`, problem `f"must not contain '..', found {directory!r}"`.
   - For `output.csv_file_name` then `output.ledger_file_name`, with keys `"output.csv_file_name"` and `"output.ledger_file_name"`: if `_FILE_NAME_PATTERN.fullmatch(name)` fails, problem `f"must be a plain file name (letters, digits, _, . and -, starting with a letter or digit), found {name!r}"`.
   - Raise each problem as `ConfigError(config.source_path, key, problem)`.

e. **Call order in `load_site_config`.** After `_check_output(config)`, add `_check_change_types(config)` then `_check_output_paths(config)`. Change nothing else in that function.

**Step 4. Change `tests/test_config_loader.py`.**

a. In `_write_modified`, change `path = tmp_path / "modified.toml"` to `path = tmp_path / REAL_SETTINGS.name`. Add a comment: the copy keeps the real file name so rule 17 (site id equals file name) passes.

b. Add `from lsg_scraper.config.loader import RESERVED_CHANGE_TYPES` and `from lsg_scraper.output.ledger import ChangeType`. Tests are outside the import rules, which scan only `src/`.

c. At the end of the "Checking rules" section (after `test_rule_14_count_must_not_be_negative`), add exactly these tests. Use `_write_modified` and `_expect_error` as the existing tests do, and `@pytest.mark.parametrize` where a list of cases is given.

| Test name | Change to the real file | Expected |
| --- | --- | --- |
| `test_rule_17_site_id_must_match_file_name` | No text change. Write the real file's text to `tmp_path / "other_site.toml"` | `_expect_error(path, "site.id")`, and the message contains `'other_site'` and `'lsgkerala_websites'` |
| `test_rule_18_change_type_must_be_well_formed` | Replace `"Website" = "website_changed"` with `"Website" = "<value>"`. 3 cases for `<value>`: `Website Changed`, empty string, `Website_changed` | Key `output.ledger_tracked_columns.Website` |
| `test_rule_18_change_type_must_not_be_built_in` | Same line. 4 cases: `initial_load`, `added`, `removed`, `no_changes` | Key `output.ledger_tracked_columns.Website`, and `built-in` is in the message |
| `test_rule_18_reserved_names_match_the_ledger` | No file | `RESERVED_CHANGE_TYPES == {change_type.value for change_type in ChangeType}` |
| `test_rule_19_directory_must_stay_inside_the_project` | Replace `directory = "output"` with `directory = "<value>"`. 6 cases: empty string, `../output`, `output/../../x`, `/output`, `C:/output`, `C:output` | Key `output.directory` |
| `test_rule_19_file_names_must_be_plain` | 7 cases of (key, old line, new value). For `csv_file_name`, replace `csv_file_name = "localbody_codes_and_names.csv"` with `csv_file_name = "<value>"`, for the values `sub/x.csv`, `../x.csv`, `..`, `.hidden.csv` and empty string. For `ledger_file_name`, replace `ledger_file_name = "localbody_codes_and_names_ledger.csv"` with `ledger_file_name = "<value>"`, for the values `../x.csv` and `a b.csv` | Key `output.<key>` |
| `test_rule_19_nested_relative_directory_is_accepted` | Replace `directory = "output"` with `directory = "data/output"` | `load_site_config(path).output.directory == "data/output"` |

   That is 23 new test cases: 1, 3, 4, 1, 6, 7 and 1 per row. Do not change or remove any existing test except the one line in 4a.

**Step 5. Change `sites/README.md`.** Only these three edits:
- In the `[output]` table, add one sentence at the end of the meaning cell of three rows. Copy the text between the fences exactly, backticks included (in a Markdown table, a bare backslash before `)` would disappear):
  - `directory` row:

    ```text
    Must be relative (no drive letter, no leading `/` or `\`), and must not contain `..`.
    ```

  - `csv_file_name` row and `ledger_file_name` row, the same sentence in both:

    ```text
    A plain file name: letters, digits, `_`, `.` and `-`, starting with a letter or digit.
    ```
- In the `[output.ledger_tracked_columns]` section, after the paragraph that ends with `"Website" = "website_changed"`, add one paragraph: `A change type uses only a-z, 0-9 and _, and must not be one of the built-in types initial_load, added, removed or no_changes.` Put each change type name in backticks.

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `75 passed`.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit in the terminal, so the hooks run, with the exact message in COMMIT.

DO NOT:
- Do not change any file other than `src/lsg_scraper/config/loader.py`, `tests/test_config_loader.py` and `sites/README.md`.
- Do not change rules 1 to 16, their messages or their order. Do not rename or refactor existing code.
- Do not change `sites/lsgkerala_websites.toml`, `docs/`, `RESUME_HERE.md` or anything in `src/lsg_scraper/output/`.
- Do not add other checks, for example "two tracked columns share a change type" or "the CSV and the ledger have the same name". If you think one is needed, list it under "Noticed but not touched".
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, stop and ask in the report.
- Do not use `--no-verify`. Do not push, add a remote, merge, or create any other branch.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `75 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 3 files changed: `sites/README.md`, `src/lsg_scraper/config/loader.py` and `tests/test_config_loader.py`.
4. `uv run pytest tests/test_config_loader.py -k "rule_17 or rule_18 or rule_19" -v`: 23 passed. Paste the list of test IDs.
5. `uv run python -c "from pathlib import Path; from lsg_scraper.config import load_site_config; print(load_site_config(Path('sites/lsgkerala_websites.toml')).site.id)"`: prints `lsgkerala_websites`.
6. `git log --oneline -2`: your commit on top of the manager's prompt commit.
7. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s00_config_checks): check site id, ledger change types and output paths

Rule 17: [site] id must equal the settings file name (O-03).
Rule 18: ledger change types are well formed and not built-in (O-04).
Rule 19: output folder is relative and file names are plain (O-04).
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 7, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
