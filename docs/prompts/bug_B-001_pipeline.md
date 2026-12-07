# Prompt bug_B-001_pipeline: a CSV or ledger that is not valid text must fail the run, not crash it

| Field | Value |
| --- | --- |
| Prompt ID | `bug_B-001_pipeline` |
| Bug | B-001 in `docs/BUG_LOG.md` (Medium) |
| Sprint | 2, pipeline phase, before the pipeline is merged into `main` |
| Engineer | Engineer B (owner of `finish.py`), in a fresh session |
| Branch | `fix/pipeline-bad-text-files`, from `feature/s02_pipeline_download_cli` at `dc54cd6`, in its own worktree |
| Status | Merged (`1e45e0e`, merge `59153f0`, 2026-12-07) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` sections 5 and 7 ("do not write wrong data"; a failed run is a result, not an exception); prompt `s02_pipeline_finish_runner` Step 3e |

## Before you run this (client only)

1. Both pipeline sessions are finished. Leave their worktrees as they are.
2. Create the fix worktree from Engineer A's pipeline branch, which already holds both engineers' work (run in PowerShell):

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b fix/pipeline-bad-text-files D:\Study\open_source\scrapper_worktrees\bug_B-001_pipeline feature/s02_pipeline_download_cli
   ```

3. Open a **new** Claude Code session with `D:\Study\open_source\scrapper_worktrees\bug_B-001_pipeline` as its working folder, and paste everything below the line. This prompt is not in the repository yet (the manager commits it with the records after the merge), so paste it in full.

## Manager pre-flight (2026-12-07, not for the engineer)

Done on a scratch clone at `dc54cd6`: the two new tests below failed before the fix (2 failed, 10 passed in `tests/test_finish.py`) and passed after it. Full check script after the fix: 4 of 4 PASS, `272 passed`. `git diff --stat dc54cd6...HEAD`: 2 files, 48 insertions. Hashes after the fix: `tests/test_finish.py` `db65e623662134df76f627a1d21a5858b1c50cc9`, `src/lsg_scraper/pipeline/finish.py` `1b8960c2a0ba0f30e93ec306d0694f241ef5b8db`. Second path found in pre-flight: `append_ledger` also reads the existing ledger, so a ledger that is not valid text crashes the run in the same way; both paths are covered. The manager did not run the pre-commit hooks.

---

TASK: Make `check_and_write` return a failed result, instead of raising `UnicodeDecodeError`, when the previous CSV or the existing ledger is not valid text in the settings' encoding. Add the two given tests. Nothing else.

BACKGROUND:
- You are Engineer B, in a fresh session. You own `src/lsg_scraper/pipeline/finish.py`. Read it, `tests/test_finish.py`, `src/lsg_scraper/output/csv_writer.py` (`read_csv`) and `src/lsg_scraper/output/ledger.py` (`append_ledger`) first.
- The bug (B-001): if `output/localbody_codes_and_names.csv` exists but its bytes are not valid in `config.output.encoding` (`utf-8-sig`), `read_csv` raises `UnicodeDecodeError`. That is a kind of `ValueError`, not one of the errors step e catches (`CsvFormatError`, `LedgerError`, `OSError`), so it escapes `check_and_write`, and then `run_site` and `recheck_saved_run`, whose `check_and_write` call is outside their `try`. The user sees a traceback instead of a failed result. `append_ledger` reads the existing ledger the same way, so a ledger file that is not valid text crashes the run after the CSV has been written.
- Nothing wrong is written in either case; the fault is the crash and the unclear message.
- The fix catches only `UnicodeDecodeError` (not all of `ValueError`), so a real programming error still shows up. The message names the file and the encoding, because the decoder's own text does not say which file it was.
- The pipeline branch has not been merged into `main` yet. Your branch starts from `feature/s02_pipeline_download_cli`, which holds both engineers' pipeline work.
- No network access, ever.

DO EXACTLY THIS:

1. Check the starting state. Run, in the worktree:
   - `uv sync`, then `git status --short`: must print nothing (uv.lock unchanged).
   - `git branch --show-current`: must be `fix/pipeline-bad-text-files`.
   - `git rev-parse HEAD`: must be `dc54cd6598096aeb6e6ebdb8edb0596248444b2d`.
   - `uv run python scripts/check.py`: 4 of 4 PASS and `270 passed`.
   If anything differs, stop and report.

2. Add the two tests first. Append this text to the end of `tests/test_finish.py`, exactly as given (two blank lines before the first `def`, one line break at the end of the file):

   ```python


   def test_previous_csv_that_is_not_valid_text_writes_nothing(tmp_path: Path) -> None:
       output = tmp_path / "output"
       output.mkdir()
       csv_path = output / "localbody_codes_and_names.csv"
       csv_path.write_bytes(b"\xff\xfe not text\r\n")
       result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
       assert not result.succeeded
       assert result.message.startswith(
           f"Saving failed, nothing was written: {csv_path} is not valid utf-8-sig text:"
       )
       assert result.csv_path is None
       assert csv_path.read_bytes() == b"\xff\xfe not text\r\n"
       assert not (output / "localbody_codes_and_names_ledger.csv").exists()


   def test_ledger_that_is_not_valid_text_is_reported(tmp_path: Path) -> None:
       output = tmp_path / "output"
       output.mkdir()
       ledger_path = output / "localbody_codes_and_names_ledger.csv"
       ledger_path.write_bytes(b"\xff\xfe not text\r\n")
       result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
       csv_path = output / "localbody_codes_and_names.csv"
       assert not result.succeeded
       assert result.message.startswith(
           f"The CSV was written to {csv_path}, but the ledger was not updated: "
           f"{ledger_path} is not valid utf-8-sig text:"
       )
       assert result.csv_path == csv_path
       assert ledger_path.read_bytes() == b"\xff\xfe not text\r\n"
   ```

   Then `git hash-object tests/test_finish.py` must print `db65e623662134df76f627a1d21a5858b1c50cc9`. Run `uv run pytest -q tests/test_finish.py`: it must show `2 failed, 10 passed`, and the two failures must be these two tests, failing with `UnicodeDecodeError`. Paste that output in the report. If the result differs, stop and report.

3. Fix `src/lsg_scraper/pipeline/finish.py`, in `check_and_write`, step e. Make exactly these two additions and nothing else.

   a. Directly after these two lines (the end of the first `try`):

   ```python
       except (CsvFormatError, LedgerError, OSError) as error:
           return _failed(f"Saving failed, nothing was written: {error}", report)
   ```

   add:

   ```python
       except UnicodeDecodeError as error:
           # The previous CSV is not text in the settings' encoding.
           return _failed(
               f"Saving failed, nothing was written: {csv_path} is not valid "
               f"{config.output.encoding} text: {error}",
               report,
           )
   ```

   b. Directly after the `except (LedgerError, OSError) as error:` block of the second `try` (the one that returns "The CSV was written to ..., but the ledger was not updated"), and before the blank line and `# f. Success.`, add:

   ```python
       except UnicodeDecodeError as error:
           # The ledger already there is not text in the settings' encoding.
           return RunResult(
               False,
               f"The CSV was written to {csv_path}, but the ledger was not updated: "
               f"{ledger_path} is not valid {config.output.encoding} text: {error}",
               csv_path,
               (),
               report,
           )
   ```

   Then `git hash-object src/lsg_scraper/pipeline/finish.py` should print `1b8960c2a0ba0f30e93ec306d0694f241ef5b8db`. If it differs, do not change anything to force it: paste `git diff src/lsg_scraper/pipeline/finish.py` in the report and say why.

4. Run `uv run pytest -q tests/test_finish.py`: `12 passed`. Then `uv run python scripts/check.py`: 4 of 4 PASS and `272 passed`.

5. Stage both files (`git add src/lsg_scraper/pipeline/finish.py tests/test_finish.py`), then run `uv run pre-commit run --all-files`. Every hook must pass or be skipped. If a hook changes a file, stage it again, run the hooks again, and report which hook changed what.

6. Commit from Git Bash, with the exact message under COMMIT, using `git commit -F - <<'EOF'` ... `EOF`.

DO NOT:
- Do not change any file other than `src/lsg_scraper/pipeline/finish.py` and `tests/test_finish.py`. Do not touch `runner.py`, `download.py`, `cli.py`, the `output` package or any other file.
- Do not catch `ValueError` or `Exception`; catch only `UnicodeDecodeError`, as given. Do not change any existing message, test or docstring.
- Do not add tests other than the two given, and do not change the given test text.
- Do not add dependencies or change `pyproject.toml` or `uv.lock`.
- No `assert` in `src/`. Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches, or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website, and do not run `lsg-scraper run`.
- Do not write the client's email into any file or report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. Anything unclear goes into the report as a question.

VERIFY (run each at the end and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `272 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat dc54cd6...HEAD`: exactly 2 files, `src/lsg_scraper/pipeline/finish.py` and `tests/test_finish.py`, 48 insertions and no deletions.
4. `git hash-object tests/test_finish.py src/lsg_scraper/pipeline/finish.py`: `db65e623662134df76f627a1d21a5858b1c50cc9`, then `1b8960c2a0ba0f30e93ec306d0694f241ef5b8db` (or the explanation from Step 3).
5. `git log --format='%h %s' dc54cd6..HEAD`: exactly one commit. `git log -1 --format=%B HEAD | head -c 4` (in Git Bash) prints `fix(`.
6. `git ls-files --eol src/lsg_scraper/pipeline/finish.py tests/test_finish.py`: both `i/lf`. `git status --short`: empty.

COMMIT (exact message):

```text
fix(bug_B-001_pipeline): fail the run, not crash, on a file that is not valid text

A previous CSV or ledger that cannot be decoded in the settings' encoding
now gives a failed result naming the file, instead of an exception.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. The failing test output from Step 2 (before the fix).
3. Changes per file, in a few lines each.
4. VERIFY results 1 to 6, each with the pasted output.
5. Hooks that changed files, and which files.
6. Commit hash and branch.
7. Questions (anything unclear; nothing decided on your own).
8. Noticed but not touched.
