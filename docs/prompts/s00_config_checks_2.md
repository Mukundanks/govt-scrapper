# Prompt s00_config_checks_2: three more settings-file checks (O-05, O-06, O-07)

| Field | Value |
| --- | --- |
| Prompt ID | `s00_config_checks_2` |
| Sprint | 0 (follow-up, before Sprint 1) |
| Engineer | Engineer A |
| Branch | `feature/s00_config_checks_2`, from `main` |
| Status | Ready |
| Written by | Manager, 2026-12-06 |
| Spec | `docs/REQUIREMENTS.md` v1.0; client decisions O-05, O-06 and O-07 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main` and the tree is clean (`git status --short` prints nothing).
2. Open a new Claude Code session with `D:\Study\open_source\scrapper` as its working folder, and paste everything below the line.

---

TASK: Add three checks (rules 20, 21 and 22) to the site settings loader, with tests and a short doc update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` (the approved specification), then `src/lsg_scraper/config/loader.py` and `tests/test_config_loader.py`. You added rules 17 to 19 in `s00_config_checks` (commit `14309fd`). This prompt adds the three items you listed under "Noticed but not touched" that the client approved:
  - **Rule 20 (O-05):** no two tracked columns may share one ledger change type, or the ledger could not tell which column changed.
  - **Rule 21 (O-07):** the CSV and ledger file names must not be Windows reserved device names such as `con.csv` or `nul`.
  - **Rule 22 (O-06):** the CSV and ledger file names must differ, or one file would overwrite the other. Windows ignores case in file names, so the comparison ignores case.
- The client decided not to change O-08 (`directory = "."` and folder names with spaces stay accepted).
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in the rest of `loader.py`.
- No network access, ever. Do not open, fetch or test against `lsgkerala.gov.in` or any other live site.

DO EXACTLY THIS:

**Step 1. Check the starting state.** Stop and report, changing nothing, if any item differs.
- `git branch --show-current` prints `main`.
- `git status --short` prints nothing.
- `git log -1 --format=%s` starts with `docs(manager): add s00_config_checks_2 prompt`.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `75 passed`.

**Step 2. Create the branch.** Run `git switch -c feature/s00_config_checks_2`.

**Step 3. Change `src/lsg_scraper/config/loader.py`.** Only these changes:

a. **Constant.** Below `RESERVED_CHANGE_TYPES`, add exactly this (the manager checked it against the project's ruff and format settings):

   ```python
   # Device names that Windows refuses as file names, with or without an
   # extension (for example con.csv). Checked on every system, so a settings
   # file that works on Linux also works on Windows.
   _WINDOWS_RESERVED_NAMES: frozenset[str] = frozenset(
       {"CON", "PRN", "AUX", "NUL"}
       | {f"COM{digit}" for digit in range(10)}
       | {f"LPT{digit}" for digit in range(10)}
   )
   ```

b. **Rule 20, in `_check_change_types`.**
   - Change the docstring to `"""Rules 18 and 20: change types are well formed, not built-in, and not shared."""`.
   - After the existing loop (rule 18), add the rule 20 check. Use the existing `_duplicates` helper on the change types, in file order. If it returns any, raise `ConfigError(path, "output.ledger_tracked_columns", f"each change type may be used by only one column; used more than once: {duplicates}")`.

c. **Rules 21 and 22, in `_check_output_paths`.**
   - Change the docstring to `"""Rules 19, 21 and 22: a relative output folder and plain, safe, different file names."""`.
   - Rule 21: inside the existing file-name loop, after the rule 19 check for that name, take the part of the name before the first dot (`name.split(".", 1)[0]`), with a comment that Windows looks only at that part. If its upper-case form is in `_WINDOWS_RESERVED_NAMES`, raise `ConfigError(path, key, f"{name!r} is a reserved device name on Windows; choose another name")`.
   - Rule 22: after the loop, if `output.csv_file_name.lower() == output.ledger_file_name.lower()`, raise `ConfigError(path, "output.ledger_file_name", f"must differ from output.csv_file_name (compared ignoring case), found {output.ledger_file_name!r}")`. Add a comment that Windows file names ignore case.

d. Change nothing else. `load_site_config` already calls both functions, so its call list stays as it is.

**Step 4. Change `tests/test_config_loader.py`.** Add exactly these tests after `test_rule_19_nested_relative_directory_is_accepted`, using `_write_modified` and `_expect_error` as the existing tests do. Where several cases are listed, use one `@pytest.mark.parametrize` test. Give each parametrized test `ids=` equal to the new values, so the test IDs stay short (you noted the long IDs last time).

| Test name | Change to the real file | Expected |
| --- | --- | --- |
| `test_rule_20_change_types_must_differ` | Replace `"Website" = "website_changed"` with `"Website" = "name_changed"` | Key `output.ledger_tracked_columns`, and `name_changed` is in the message |
| `test_rule_21_reserved_device_names_are_refused` | 8 cases of (key, old line, new value). For `csv_file_name`, replace `csv_file_name = "localbody_codes_and_names.csv"` with `csv_file_name = "<value>"`, for the values `con.csv`, `CON.csv`, `nul`, `com1.csv`, `lpt9.backup.csv` and `Aux.csv`. For `ledger_file_name`, replace `ledger_file_name = "localbody_codes_and_names_ledger.csv"` with `ledger_file_name = "<value>"`, for the values `prn.csv` and `com0.csv` | Key `output.<key>`, and `reserved` is in the message |
| `test_rule_21_similar_names_are_accepted` | Replace the `csv_file_name` line as above. 4 cases: `console.csv`, `com10.csv`, `nullable.csv`, `contacts.csv` | `load_site_config(path).output.csv_file_name == value` |
| `test_rule_22_file_names_must_differ` | Replace the `ledger_file_name` line as above. 2 cases: `localbody_codes_and_names.csv` and `LOCALBODY_CODES_AND_NAMES.CSV` | Key `output.ledger_file_name` |

   That is 15 new test cases: 1, 8, 4 and 2 per row. Do not change or remove any existing test.

**Step 5. Change `sites/README.md`.** Only these edits. Copy the text between the fences exactly, backticks included.
- In the `[output]` table, add at the end of the `csv_file_name` meaning cell:

  ```text
  Not a Windows device name such as `con` or `nul`, with or without an extension.
  ```

- Add the same sentence at the end of the `ledger_file_name` meaning cell, then this one after it:

  ```text
  Must differ from `csv_file_name`, ignoring upper and lower case.
  ```

- In the `[output.ledger_tracked_columns]` section, at the end of the paragraph that starts `A change type uses only`, add:

  ```text
  Each change type may be used by only one column.
  ```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `90 passed`.
- Check that `loader.py`, `test_config_loader.py` and `sites/README.md` have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit in the terminal, so the hooks run, with the exact message in COMMIT.

DO NOT:
- Do not change any file other than `src/lsg_scraper/config/loader.py`, `tests/test_config_loader.py` and `sites/README.md`.
- Do not change rules 1 to 19, their messages or their order. Do not rename or refactor existing code.
- Do not change `sites/lsgkerala_websites.toml`, `docs/`, `RESUME_HERE.md` or anything in `src/lsg_scraper/output/`.
- Do not add other checks (for example reserved names in `output.directory`, or names ending with a dot). If you think one is needed, list it under "Noticed but not touched".
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes, as you did for SIM300 last time, and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, delete branches or create any other branch.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `90 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 3 files changed: `sites/README.md`, `src/lsg_scraper/config/loader.py` and `tests/test_config_loader.py`.
4. `uv run pytest tests/test_config_loader.py -k "rule_20 or rule_21 or rule_22" -v`: 15 passed. Paste the list of test IDs.
5. `uv run python -c "from pathlib import Path; from lsg_scraper.config import load_site_config; print(load_site_config(Path('sites/lsgkerala_websites.toml')).output.ledger_file_name)"`: prints `localbody_codes_and_names_ledger.csv`.
6. `git ls-files --eol src/lsg_scraper/config/loader.py tests/test_config_loader.py sites/README.md`: all three show `i/lf`.
7. `git log --oneline -2`: your commit on top of the manager's prompt commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s00_config_checks_2): check shared change types, reserved and equal file names

Rule 20: each ledger change type is used by only one column (O-05).
Rule 21: CSV and ledger file names are not Windows device names (O-07).
Rule 22: CSV and ledger file names differ, ignoring case (O-06).
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
