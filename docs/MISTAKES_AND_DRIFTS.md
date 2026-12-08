# Mistakes and drifts

Part A records mistakes and near misses. Part B records drifts from the approved specification (`docs/REQUIREMENTS.md`). Nothing is deleted; corrections go under the entry.

Status values: Open, Mitigated, Closed, Accepted. A drift needs the client's approval ("Decided by").

## Part A: Mistakes and near misses

### M-001: Hook run before files were staged (manager prompt error)

- Date: 2026-12-06
- Prompt: `s00_skeleton`, Step 11
- What happened: The prompt ran `uv run pre-commit run --all-files` before `git add -A`. In a new repository no file is tracked yet, so every hook was skipped and the step checked nothing. Engineer A noticed, ran the hooks again after staging (all passed), and reported it.
- Effect: None. The hooks also ran at commit time.
- Safeguard: In future prompts, stage first (`git add`), then run `pre-commit run --all-files`, then commit.
- Status: Mitigated

### M-002: Prompt did not foresee `uv init` writing the client's email (near miss)

- Date: 2026-12-06
- Prompt: `s00_skeleton`, Step 2
- What happened: `uv init` wrote `authors = [{ name, email }]` into `pyproject.toml`, using the git identity. The prompt did not mention this. Engineer A removed the `authors` entry because the prompt forbids the email in any file, and checked that the email is in no committed file.
- Effect: None. The manager confirmed with `git grep` that the email is not in any tracked file.
- Safeguard: When a prompt uses a generator (`uv init`, templates), list what it writes and say what to keep. Personal data rules are stated in every prompt.
- Status: Mitigated

### M-003: Prompt gave a test line that ruff rejects (manager prompt error)

- Date: 2026-12-06
- Prompt: `s00_config_checks`, Step 4c
- What happened: The prompt gave the assert as `RESERVED_CHANGE_TYPES == {...}`. Ruff's SIM300 rule (constant on the left) rejects that order. Engineer A swapped the two sides, which checks the same thing, with no `noqa` and no rule change, and asked for confirmation.
- Effect: None. The manager confirmed the swap and re-ran the check script (4 of 4 PASS, 75 tests).
- Safeguard: When a prompt gives exact code, check that line against the project's ruff rules before sending, or describe the check in words and leave the exact form to the engineer.
- Status: Mitigated

### M-004: Prompt did not say how to commit, and PowerShell added a BOM to the message (manager prompt gap)

- Date: 2026-12-07
- Prompt: `s01_fetching_http_client`, Step 6 and COMMIT
- What happened: The prompt gave the exact commit message but not how to pass it to git. Engineer A's first commit was made from PowerShell, and its message started with a hidden UTF-8 byte-order mark. Engineer A noticed, amended the commit from Bash with the same message (only the message changed), and reported it.
- Effect: None. The manager checked the first bytes of both wave 1 commit messages: both start with `feat(`.
- Safeguard: From wave 2 on, prompts say to write the message to a file and commit with `git commit -F <file>` from Git Bash, and a VERIFY step checks that the message starts with `feat(`.
- Status: Mitigated

### M-005: VERIFY compared with a moving `main` (manager prompt error)

- Date: 2026-12-07
- Prompts: `s01_fetching_helpers` and `s01_processing_records`, VERIFY 3
- What happened: VERIFY 3 used `git diff --stat main`, which compares the branch with `main` as it is at that moment. The client created the worktrees from `ece92cb`; the manager then committed the O-17 to O-19 decisions to `main` (`33702f3`) while the engineers were working. Both diffs showed 4 extra documentation files (the manager's commit, in reverse). Both engineers reported it, showed the correct `main...HEAD` diff, and did not rebase or merge.
- Effect: None. The manager confirmed each branch's own changes against its base and merged both without conflicts.
- Safeguard: From wave 3 on, VERIFY uses `git diff --stat main...HEAD` (only the branch's own changes). The manager does not commit to `main` while a wave is running unless the client agrees.
- Status: Mitigated

### M-006: Prompt's error list missed text-decoding errors (manager prompt gap)

- Date: 2026-12-07
- Prompt: `s02_pipeline_finish_runner`, Step 3e
- What happened: Step 3e told Engineer B which errors to turn into a failed result when saving: `CsvFormatError`, `LedgerError`, `OSError`. Reading the previous CSV and the existing ledger can also raise `UnicodeDecodeError` when the file is not valid text in the settings' encoding. That error escapes the runner, and the user sees a traceback. Engineer A found it in the pair review; both engineers left it unchanged and reported it. The manager's pre-flight had no test with an unreadable file.
- Effect: None on data (nothing wrong is written). Logged as bug B-001; fixed by `bug_B-001_pipeline` before the pipeline is merged.
- Safeguard: When a prompt lists the errors to catch around a file read, include decoding errors, and the pre-flight adds a test with bytes that are not valid text for every file the code reads.
- Status: Mitigated

### M-007: Paste-in text for an engineer stated a step as done before it was (manager error)

- Date: 2026-12-08
- Prompt: `s02_ci_workflow`, answers to the engineer's starting-state questions
- What happened: The engineer stopped at Step 1 because the prompt file was not on `main` (PR #4 not yet merged; the worktree was created before it). The manager's paste-in answer said "the records PR has now been merged" and was written as a fact, not as a condition. It was pasted before the client had pushed the new commit and merged PR #4, so the engineer's fast-forward did nothing and the engineer stopped again. The engineer asked before fetching, as the prompt requires.
- Effect: Two extra round trips; no wrong change. The engineer's Step 1 check caught it both times.
- Safeguard: Text the manager gives for an engineer states only what the manager has seen in a tool result; anything still to be done by the client is written as "after the client has done X", and the manager checks `main` (`git ls-files` of the prompt) before telling the client to paste.
- Status: Mitigated

### M-008: Whitespace rule C-01 let line breaks reach the dataset, and the first output check missed a case (manager spec gap)

- Date: 2026-12-08
- Where: Spec C-01 (the manager's recommendation, accepted 2026-12-06), the `s01_parsing_table` prompt, and the manager's first check of the live run's CSV
- What happened: C-01 kept whitespace inside a cell unchanged. Discovery read only pages 0 and 59, which hold no such name, and no check looked at the characters inside a value. The first live run then wrote 14 names that a browser shows with one space: 13 with a line break from the HTML and 1 with two spaces. The manager's first CSV check split the file on line breaks (which hid the 13) and did not look for double spaces (which hid the 14th); it found them only by parsing the CSV properly and by comparing with a re-check.
- Effect: Nothing was committed; the run's CSV stays untracked until the fix. Issue #19, one fix prompt, and a re-check of the saved pages (no new download).
- Safeguard: (1) Check 9 "Clean text" now refuses any value with a line break, tab, other control character or extra spaces, so this kind of fault stops the run. (2) The manager checks an output file with the `csv` module (`newline=""`), never by splitting lines, and looks for control characters and double spaces in every cell. (3) When a spec rule copies text from a source, the manager looks at more than the sample pages before recommending it (here: the whole saved live run).
- Status: Mitigated

## Part B: Drifts

### D-001: No `authors` field in `pyproject.toml`

- Date: 2026-12-06
- Original: `uv init` default (`authors` with name and email). The spec says nothing about it.
- Now: No `authors` field (removed by Engineer A to keep the email out).
- Why: The client's email must not appear in any file.
- Question: Add `authors` back with the name only, or leave it out until publishing? (O-01 in `RESUME_HERE.md`.)
- Decision: Leave it out until the publishing decision.
- Decided by: Client, 2026-12-06
- Status: Accepted
- Update 2026-12-07: Publishing decided. `authors` is added back, names only, no email: the client (Mukundanks) as author and Claude (Anthropic) as co-author, with the MIT licence (client's decisions). Done by prompt `s02_publish_licence_authors`. The copyright line in `LICENSE` names only the client.

### D-002: `output` built by Engineer A, in parallel with `validation`

- Date: 2026-12-07
- Original: Spec section 10 names Engineer B as the owner of `output`. The Sprint 1 plan in `RESUME_HERE.md` had Engineer B build `validation` in wave 3 and `output` in wave 4, with Engineer A free in both waves.
- Now: Wave 3 runs both at once: `s01_validation_checks` (Engineer B) and `s01_output_files` (Engineer A). Engineer A owns `output` from now on, and its package README says so.
- Why: The two modules do not depend on each other (the pipeline joins them in Sprint 2), and Engineer A had no work in waves 3 and 4.
- What is better: Sprint 1 ends one wave earlier, and no engineer sits idle.
- Trade-off: `output` bugs now go to Engineer A, not to the owner named in the spec. Engineer A starts `output` without having built `processing`, whose `Record` type it uses; the prompt points to that file.
- Decided by: Client, 2026-12-07
- Status: Accepted

### D-003: Sprint 2 built by both engineers together, pipeline first, then web

- Date: 2026-12-07
- Original: Spec section 12 gives Sprint 2 to Engineer A (`web`) and Engineer B (`pipeline` and command line), working in parallel. Spec section 10 names Engineer B as the owner of `pipeline`.
- Now: Both engineers build the pipeline together, then both move to `web`. They work at the same time on their own branches, talk directly (session to session, with each keeping a log file), find each other's bugs, and merge each other's branch. Pipeline split: Engineer A owns `download.py` and the `run` and `recheck` commands in `cli.py`; Engineer B owns `finish.py`, `runner.py` and the pipeline README; `run_types.py` is shared. Anything outside a prompt's scope is a change request, checked by the manager and decided by the client.
- Why: The client wants the pipeline finished sooner, with both engineers on the critical path instead of waiting for each other.
- What is better: No engineer is idle, and each half is read by a second engineer before the manager's review.
- Trade-off: More coordination, and engineers merge each other's branches (a new permission, limited to the partner's branch). Bug routing for `pipeline` follows the file owner, not the spec's single owner. The `web` split is decided when its prompts are written.
- Decided by: Client, 2026-12-07
- Status: Accepted

### D-004: the web UI's data table fills in at the check step, not page by page

- Date: 2026-12-08
- Original: Spec section 7 asks for "rows collected out of 1200" as progress and a data table "that fills in as rows arrive".
- Now: The pipeline reads the tables only after every page is downloaded (`finish.py`, step "Checking counts"), so the UI shows pages done, the total and the current URL live, and the rows, the row count and the letter counts appear together at the check step, already sorted and renumbered.
- Why: Showing rows page by page needs a pipeline change (reading each page's table during the download), one more prompt and review cycle.
- What is better: No change to the reviewed pipeline; the table never shows unsorted or unchecked rows.
- Trade-off: During the download (about 60 pages, up to 10 minutes) the table stays empty and only the page progress moves.
- Decided by: Client, 2026-12-08 (O-42)
- Status: Accepted
