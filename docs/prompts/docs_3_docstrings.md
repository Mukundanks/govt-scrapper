# Prompt docs_3_docstrings: bring five docstrings up to date (Issue #3)

| Field | Value |
| --- | --- |
| Prompt ID | `docs_3_docstrings` |
| Issue | https://github.com/Mukundanks/govt-scrapper/issues/3 (Low, `documentation`) |
| Engineer | Engineer A (owns 3 of the 5 files; client's choice, 2026-12-08) |
| Branch | `fix/3-docstrings`, from `main`, in its own worktree |
| Status | Ready |
| Written by | Manager, 2026-12-08 |
| Decisions | Client, 2026-12-08: docstrings only; the suggested UTF-16 hint in the failure message is not done (the message already names the file and encoding) |

## Before you run this (client only)

1. Merge the manager's records PR that adds this prompt, then update local `main` and check the prompt is there (both must succeed):

   ```powershell
   git -C D:\Study\open_source\scrapper pull --ff-only origin main
   ```

   ```powershell
   git -C D:\Study\open_source\scrapper ls-files --error-unmatch docs/prompts/docs_3_docstrings.md
   ```

2. Create the worktree (PowerShell):

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b fix/3-docstrings D:\Study\open_source\scrapper_worktrees\docs_3_docstrings main
   ```

3. Open a new Claude Code session with that folder as its working folder and paste everything below the line.

## Manager pre-flight (2026-12-08, not for the engineer)

Done on a scratch clone of `main` at `8c9a04c` with exactly the five replacements below, applied by script from these same strings: every old text occurs once; check script 4 of 4 PASS, 272 tests; `pre-commit run --all-files` all Passed or Skipped; 13 insertions, 2 deletions. Facts checked in the code: the checks name pages by number and `detail` is empty when a check passes; `read_csv` and `append_ledger` open the file with the given encoding, so bad bytes raise `UnicodeDecodeError` (a `ValueError`) before anything is written; `download_pages` calls `robots_url_for` (raises `ValueError` for a URL that is not absolute `http`/`https`) and `PageCache.save` (raises `ValueError` for an index above 999), and the settings check neither the URL scheme nor an upper limit for `max_pages`; the runner already turns `ValueError` into a failed run.

---

TASK: Bring five docstrings up to date (Issue #3) by making exactly the five text replacements below, and nothing else.

BACKGROUND:
- Issue #3: after the pipeline and the B-001 fix, five docstrings no longer say what the code does. Behaviour is correct and tested; only documentation changes.
- The client decided: docstrings only. No message, code or test changes.
- The text blocks below show the exact lines, with their leading spaces. Copy them exactly; each ends with a line break.

DO EXACTLY THIS:

1. Check the starting state: `uv sync`, then `git status --short` prints nothing; `git branch --show-current` is `fix/3-docstrings`; `git rev-parse HEAD` equals `git rev-parse main`, and `git rev-parse main` equals `git rev-parse origin/main`; `git ls-files docs/prompts/docs_3_docstrings.md` prints the path; `uv run python scripts/check.py` shows 4 of 4 PASS and `272 passed`. If anything differs, stop and report. Do not fetch, pull or merge to fix it.

2. In `src/lsg_scraper/validation/checks.py`, replace exactly this text (it appears once):

```text
        detail: Extra help when the check failed (for example a page URL).
```

with exactly this text:

```text
        detail: Extra help when the check failed, for example the numbers of
            the pages at fault or the repeated values. Empty when it passed.
```

`git hash-object src/lsg_scraper/validation/checks.py` must print `9409fc735d9aaa43cc563e3ee66741a26f80749c`.

3. In `src/lsg_scraper/output/csv_writer.py`, replace exactly this text (it appears once):

```text
        CsvFormatError: If the file is empty, a header name is used twice,
            or a data row has a different number of values than the header.
```

with exactly this text:

```text
        CsvFormatError: If the file is empty, a header name is used twice,
            or a data row has a different number of values than the header.
        UnicodeDecodeError: If the file is not valid text in ``encoding``
            (a subclass of ``ValueError``).
```

`git hash-object src/lsg_scraper/output/csv_writer.py` must print `1efc2490e21069994ec82a15f0c5d00847ec8835`.

4. In `src/lsg_scraper/output/ledger.py`, replace exactly this text (it appears once):

```text
            another header row or does not end with a line break. Nothing
            is written then.
```

with exactly this text:

```text
            another header row or does not end with a line break. Nothing
            is written then.
        UnicodeDecodeError: If the existing ledger is not valid text in
            ``encoding`` (a subclass of ``ValueError``). Nothing is written
            then.
```

`git hash-object src/lsg_scraper/output/ledger.py` must print `41fb163b773b6f408e7c692ca595d039d078c0f9`.

5. In `src/lsg_scraper/pipeline/download.py`, replace exactly this text (it appears once):

```text
        OSError: If a page cannot be saved.
        FileExistsError: If a page of this run was already saved.
```

with exactly this text:

```text
        OSError: If a page cannot be saved.
        FileExistsError: If a page of this run was already saved.
        ValueError: If ``first_page_url`` is not an absolute ``http`` or
            ``https`` URL, or the run reaches more than 1000 pages (the
            limit of saved page names) because ``max_pages`` is higher.
```

`git hash-object src/lsg_scraper/pipeline/download.py` must print `2de066aec39961b669726c00e556871b91105e70`.

6. In `src/lsg_scraper/pipeline/finish.py`, replace exactly this text (it appears once):

```text
        where the CSV was written and then the ledger could not be. Nothing
        is raised for bad data or for a file that cannot be written.
```

with exactly this text:

```text
        where the CSV was written and then the ledger could not be. Nothing
        is raised for bad data, for a file that cannot be written, or for a
        previous CSV or ledger that is not valid text in the settings'
        encoding.
```

`git hash-object src/lsg_scraper/pipeline/finish.py` must print `0f45e4d8996827f1ac292508fad2f6c6062c1b9a`.

7. Run `uv run python scripts/check.py` (4 of 4 PASS, `272 passed`). Stage the five files, run `uv run pre-commit run --all-files` (every hook Passed or Skipped), then commit from Git Bash with `git commit -F - <<'EOF'` ... `EOF`, using the exact message under COMMIT.

DO NOT:
- Do not change any file other than the five named above, and in them nothing but the five replacements. No other docstring, comment, message, code or test changes, even if you find more out-of-date text (list it under "Noticed but not touched").
- Do not change the failure messages in `finish.py` (the UTF-16 hint is not part of this task).
- Do not loosen any tool setting. Do not use `--no-verify`. Do not push, fetch, add a remote, open a PR, merge, rebase, amend, or create other branches. If a commit goes wrong, stop and report.
- Do not contact any live website. Do not add a `Co-Authored-By` line to the commit. Do not make decisions of your own; anything unclear is a question in the report.

VERIFY (paste each result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `272 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly the five files; 13 insertions, 2 deletions.
4. `git hash-object src/lsg_scraper/validation/checks.py src/lsg_scraper/output/csv_writer.py src/lsg_scraper/output/ledger.py src/lsg_scraper/pipeline/download.py src/lsg_scraper/pipeline/finish.py`: the five values above, in this order.
5. `git log --format='%h %s' main..HEAD`: one commit; `git log -1 --format=%B HEAD | head -c 5` prints `docs(`; the subject ends with `(#3)`.
6. `git log -1 --format=%ae HEAD` ends with `users.noreply.github.com` (do not paste the address itself; just say yes or no).
7. `git ls-files --eol src/lsg_scraper/validation/checks.py src/lsg_scraper/output/csv_writer.py src/lsg_scraper/output/ledger.py src/lsg_scraper/pipeline/download.py src/lsg_scraper/pipeline/finish.py`: all `i/lf`. `git status --short`: empty.

COMMIT (exact message):

```text
docs(docs_3_docstrings): bring five docstrings up to date (#3)

CheckResult.detail, the Raises sections of read_csv, append_ledger and
download_pages, and what check_and_write never raises for.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file.
3. VERIFY results 1 to 7.
4. Hooks that changed files, and which files.
5. Commit hash and branch.
6. Questions.
7. Noticed but not touched.
