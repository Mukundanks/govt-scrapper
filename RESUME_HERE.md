# Resume here

Manager's handoff file for lsg-scraper. Update after every step so a new chat can continue from it.

## Current state (2026-12-07)

- Spec: `docs/REQUIREMENTS.md` v1.0, approved 2026-12-06.
- Sprint 0 (`s00_skeleton`, Engineer A) is merged on `main` as `236ad6c` and was reviewed by the manager. The manager re-ran `uv run python scripts/check.py` (4 of 4 PASS, 52 tests), checked the sample page hashes, the clean tree, and that the client's email is in no tracked file.
- `s00_config_checks` (Engineer A, rules 17 to 19) is merged on `main` as `14309fd` (fast-forward) and was reviewed by the manager. Check script on merged `main`: 4 of 4 PASS, 75 tests.
- `s00_config_checks_2` (Engineer A, rules 20 to 22) is merged on `main` as `a0448bb` (fast-forward) and was reviewed by the manager. Check script on merged `main`: 4 of 4 PASS, 90 tests.
- `s00_config_checks_3` (Engineer A, rules 23 and 24, for O-09 and O-10) is merged on `main` as `cdf3c1c` (fast-forward) and was reviewed by the manager. Check script on merged `main`: 4 of 4 PASS, 109 tests. Sprint 0 is closed.
- Sprint 1 wave 1 is merged on `main` and was reviewed by the manager: `s01_fetching_http_client` (Engineer A, `d916538`, fast-forward) and `s01_parsing_table` (Engineer B, `16cf673`, merge commit `1edd952`). Check script on merged `main`: 4 of 4 PASS, 147 tests.
- Sprint 1 wave 2 is merged on `main` and was reviewed by the manager: `s01_fetching_helpers` (Engineer A, `76896c1`, merge `edc9636`) and `s01_processing_records` (Engineer B, `2d7b93e`, merge `7f33334`). Check script on merged `main`: 4 of 4 PASS, 195 tests.
- Sprint 1 wave 3 is merged on `main` and was reviewed by the manager: `s01_output_files` (Engineer A, `54ea4e6`, fast-forward) and `s01_validation_checks` (Engineer B, `f477555`, merge `20231ba`). Check script on merged `main`: 4 of 4 PASS, 237 tests. Sprint 1 is closed (wave 4 was dropped by D-002).
- Sprint 2 pipeline phase is merged on `main` and was reviewed by the manager: `s02_pipeline_download_cli` (Engineer A, `2cee1ad`, `a908dd1`), `s02_pipeline_finish_runner` (Engineer B, `1432266`, `8079e54`) and the B-001 fix `bug_B-001_pipeline` (Engineer B, fresh session, `1e45e0e`), all merged through `fix/pipeline-bad-text-files` as `59153f0`. Check script on merged `main`: 4 of 4 PASS, 272 tests. The manager's records commit `c5effaa` is on `main` (fast-forward by the client).
- Working: the `config` module (loading and 24 checks), all of `fetching` (`PoliteHttpClient`, robots.txt, page discovery, saved pages), `parsing` (`parse_table`), `processing` (`build_records`, `sort_and_renumber`), `validation` (`run_checks`), `output` (`write_text_atomically`, `write_csv_atomically`, `read_csv`, `compute_changes`, `append_ledger`), `pipeline` (`download_pages`, `check_and_write`, `run_site`, `recheck_saved_run`, `list_site_ids`), the `run` and `recheck` commands, tooling, architecture tests, network block in tests.
- Stubs: `web` and the `ui` command (`_handle_ui` still raises `NotImplementedError`).
- Worktrees: all engineer worktrees are removed (wave 3 and the three pipeline ones); feature and fix branches are kept. The two pair logs (`D:\Study\open_source\scrapper_worktrees\s02_pair_log_A.md` and `..._B.md`, never in git) are still there; reviewed, and the client may delete them.
- No open items, no prompt running. Fix queue: one later small docs prompt (see Fix queue).
- Sprint 2 way of working, decided by the client 2026-12-07 (D-003, O-23 to O-25): both engineers work together, pipeline first (done), then `web`. Each owns files on their own branch, they talk directly (session to session) and each keeps a log file outside git, they review each other's code, report bugs to the owner, merge each other's branch (`git merge --no-ff` of the partner's branch only), and send anything outside scope to the client as a change request, which the manager checks against the project rules and security policy.
- Next: the `web` phase prompts, written when the client asks: both engineers together under the same pairing rules; the manager proposes the split (spec section 7 and 10) and asks the client any open questions first. The first live run stays the client's, from the web UI, after Sprint 2.
- Notes carried from the pipeline into `web`: (1) The UI shows the run's one `ProgressSnapshot` (status text, pages done and total, counts, check results, `result_message`); `run_site` and `recheck_saved_run` never raise for a failed run and return a `RunResult`. (2) A failure message can have several lines (one per page); the status shows only the first line, the full message is in `result_message`. (3) Known gap, accepted: if the CSV is written and then the ledger cannot be, the run fails with a message that says so. (4) Robots.txt that cannot be read stops the run (O-25). (5) Folder timestamps are `%Y-%m-%dT%H-%M-%S` in the settings offset; ledger timestamps are ISO with offset.

## History rewrite before publishing (2026-12-07)

All commits on every branch were rewritten with `git filter-repo --mailmap` so that author and committer use the client's GitHub noreply address instead of the personal email (nothing had been pushed). Files and messages are unchanged: `main^{tree}` is `acaa539` before and after. **Every commit hash in these records written before this note is an old hash.** The full old-to-new map is in `D:\Study\open_source\scrapper\.gitilter-repo\commit-map` (local only). Key ones: `236ad6c` -> `96b3cfd` (skeleton), `54ea4e6` -> `3741235`, `20231ba` -> `d01dcaf` (Sprint 1 end), `7912122` -> `5cfe13d`, `1e45e0e` -> `0cee522` (B-001 fix), `59153f0` -> `9475937` (pipeline merge), `c5effaa` -> `b2dfe8e`, `35fe76f` -> `287d87d`. A mirror backup of the old history is at `D:\Study\open_source\scrapper_backup_before_rewrite.git`; it still holds the personal email, so it must never be pushed. The global git email is now the noreply address, so new commits are safe.

## Sprint 1 plan (waves of two parallel prompts)

Each wave starts from `main` after the previous wave is merged, so step 1 baselines always include merged work (M-009 in the LSGD project). Test counts are written into each prompt at that time.

| Wave | Engineer A | Engineer B |
| --- | --- | --- |
| 1 | `s01_fetching_http_client`: `PoliteHttpClient.get_text` | `s01_parsing_table`: `parse_table` |
| 2 | `s01_fetching_helpers`: `robots.py`, `page_discovery.py`, `page_cache.py` | `s01_processing_records`: `build_records`, `sort_and_renumber` |
| 3 | `s01_output_files`: `csv_writer.py` and `ledger.py` (D-002) | `s01_validation_checks`: `run_checks` |

Wave 4 is no longer needed: Sprint 1 ends with wave 3.

Wave 1 totals, confirmed: 134 (A alone), 122 (B alone), 147 (both merged).
Wave 2 totals, confirmed: 183 (A alone), 159 (B alone), 195 (both merged).
Wave 3 totals, confirmed: 222 (A alone, 27 new tests), 210 (B alone, 15 new tests), 237 (both merged).

## Locked decisions

See `docs/REQUIREMENTS.md` section 15 (client answers) and section 14 (C-01 to C-05).

## Team and process

- The client runs every engineer instance. The manager writes prompts, reviews reports against the real files, and keeps these records. The manager writes no code.
- Two engineers: Engineer A and Engineer B.
- One prompt, one task. Prompts are saved in `docs/prompts/`, with the ledger in `docs/prompts/README.md`.
- Parallel work: each instance in its own git worktree and branch. Step 1 checks branch, clean tree and HEAD.
- Engineers commit in the terminal so the hooks run. Never `--no-verify`.

## How a Sprint 1 prompt is written and run (lessons so far)

- The client creates each engineer's worktree with the one command in the prompt's "Before you run this" section: `git -C D:\Study\open_source\scrapper worktree add -b feature/<prompt id> D:\Study\open_source\scrapper_worktrees\<prompt id> main`. The engineer runs `uv sync` first (each worktree has its own `.venv`).
- Step 1 checks: branch name, clean tree, `git rev-parse HEAD` equals `git rev-parse main`, the prompt file is tracked, and the check script count.
- Pre-flight: the manager writes the full test file(s), runs them with a trial implementation on a throw-away clone in the manager's temporary folder (alone and together with the parallel prompt), then embeds the exact test files in the prompt with their `git hash-object` values. VERIFY checks the hash. Test counts: this branch alone, and both merged.
- Known traps: ruff S311 (seeded `random.Random` in tests), RUF036 (`None` last in unions), RUF001 (Malayalam `ം` in a mixed string), S101 (no `assert` in `src/`); a fake requests adapter skips the charset guess; SIM115 (`NamedTemporaryFile` without `with`; use `mkstemp`); on Windows `Path.write_text` turns `\r\n` into `\r\r\n`, so tests that need exact line endings write bytes.
- Commit from Git Bash with `git commit -F - <<'EOF'` (M-004); VERIFY checks the message starts with `feat(`. No amend: if a commit goes wrong, stop and report.
- VERIFY uses `git diff --stat main...HEAD` (M-005). The manager does not commit to `main` while a wave is running unless the client agrees.
- Review: check base commit, files changed against the base, test hashes, message bytes, no email (`git grep`), read the code against every rule, re-run the check script per branch and on both merged in a scratch clone. Merge: first branch fast-forward if possible, else `--no-ff` merge commits; re-run the check script on `main`; then remove the worktrees (close the engineer sessions first, or Windows keeps the folders).
- Nobody but the client contacts the live site. The first live run is the client's, from the web UI, after Sprint 2.

## How the paired Sprint 2 work ran (lessons)

- Both prompts carry one identical PAIRING RULES block (table of prompts, branches, worktrees, files and logs; rules 1 to 8). Shared files (`run_types.py`) are given byte for byte in both prompts, so the cross-merges are clean.
- Direct messaging (`ListAgents` / `SendMessage`) worked both ways; the logs were a record only. Each engineer reviewed the partner's files against the partner's prompt; the pair found one real gap (B-001) and reported it instead of changing code.
- Review of a paired phase: both reports, both logs, both branches (same files, all hashes), every commit message, the check script on the branch head in a scratch clone.
- A bug found before the merge is fixed in a fresh session on a `fix/...` branch made from the pipeline branch head, and that fix branch is what gets merged into `main` (one merge carries everything).
- Known trap added (M-006): any prompt that lists errors to catch around a file read must include decoding errors (`UnicodeDecodeError`), and the pre-flight tests bytes that are not valid text for every file the code reads.
- `git merge --no-ff --no-edit <partner branch>` counts as "the default merge message".

## Setup (Windows)

1. Install uv: `py -m pip install --user uv`, then `uv --version` in a new PowerShell window.
2. In `D:\Study\open_source\scrapper`: `uv sync`, then `uv run pre-commit install`.
3. Checks: `uv run python scripts/check.py`.

## Open items (waiting on the client)

None.

## Closed items

All decided by the client on 2026-12-06, accepting the manager's recommendation. O-05 to O-08 were raised by Engineer A in `s00_config_checks`, O-09 to O-11 in `s00_config_checks_2` (decided 2026-12-07), O-12 in `s00_config_checks_3` (decided 2026-12-07), O-13 to O-16 in the Sprint 1 wave 1 prompts, and O-17 to O-19 in the wave 2 prompts, and O-20 to O-22 in the wave 3 prompts, and O-23 to O-25 asked by the manager for Sprint 2 (all decided 2026-12-07).

| ID | Question | Decision |
| --- | --- | --- |
| O-01 | `authors` in `pyproject.toml` (D-001) | Leave it out until the publishing decision. |
| O-02 | `Co-Authored-By` line in engineer commits | No. Prompts give the exact message, with no co-author line. |
| O-03 | `[site] id` must match the file name | Add the check, in one small config prompt before Sprint 1. |
| O-04 | Extra config checks: ledger change-type names (well formed, not a built-in type such as `added`); output folder and file names (relative, no `..`, plain file names) | Add them in the same config prompt as O-03. |
| O-05 | Two tracked columns may share one change type | Add a check (no two tracked columns share a change type). |
| O-06 | `csv_file_name` and `ledger_file_name` may be the same | Add a check (the two names must differ). |
| O-07 | Windows reserved names such as `con.csv` pass the file-name rule | Add a check (reject reserved device names). |
| O-08 | `directory = "."` and folder names with spaces are accepted | No change; both are safe. |
| O-09 | `output.directory` may contain a Windows device name such as `con` or `data/nul` | Add a check, in the same small prompt as O-10. |
| O-10 | A file name ending with a dot (`x.csv.`) is accepted, and Windows strips the dot | Require file names to end with a letter or digit. |
| O-11 | Rule 22 compares file names, not full paths | No change; both files share one output folder. |
| O-12 | A folder name in `output.directory` ending with a dot or a space (`data./x`) is accepted; Windows drops it, so the folder name differs between Windows and Linux | No change for now. Add it as a one-line rule if the config checks are touched again. |
| O-13 | `Retry-After` (spec section 6): the spec says obey it, capped at 120 seconds. If the server asks for less than the backoff (for example 5 seconds against 10), wait the longer one. If it sends a date instead of seconds, ignore it and use the backoff. | Accepted as recommended: yes to both: always at least as polite as the backoff, and date parsing adds risk for no real gain. |
| O-14 | A TLS certificate error: retry it like a connection error, or stop at once? | Accepted as recommended: stop at once with a clear "certificate" message. Retrying a bad certificate cannot help, and verification is never switched off. |
| O-15 | A page whose `Content-Type` has no charset is read as UTF-8 (the site is UTF-8). Bytes that are not valid text stop the run instead of being replaced. | Accepted as recommended: yes; "do not write wrong data". |
| O-16 | Parser strictness: the selector must match exactly one `<table>`; a missing header row or a row with a different number of cells than the header stops the run. | Accepted as recommended: yes; a misaligned row would put names under the wrong column. |
| O-17 | A Next or Last link that leads to another site, or from `https` to `http`, stops the run instead of being followed. | Accepted as recommended: robots.txt and politeness are checked for this site only, and the data must come from this site. |
| O-18 | Saved pages: a run folder or page file that already exists is never overwritten (the run stops), and pages are saved as UTF-8 text with line endings unchanged. | Accepted as recommended: two runs never mix, and the saved copy is exactly what was read. |
| O-19 | Processing: if any page lacks a column the output needs, the run stops. Sorting is plain text order of `Localbody Code`, and records with equal codes keep their page order (duplicates are then caught by validation check 7). | Accepted as recommended. |
| O-20 | Validation report shape: every check runs even after one fails; the letter count gives one result per letter (`Count B` ... `Count M`) and the unique check one result per column, so the UI can colour each one; failed pages are named by number (the pipeline adds the URL); serial numbers must be 1 to T, where T is the number of rows collected (the total of 1200 is a separate check); lists in the detail line stop after 10 items ("and 2 more"). | Accepted as recommended. It gives the UI exactly what spec section 7 asks for, and each wrong count is visible on its own. |
| O-21 | Safe writing: the CSV uses the `csv` module's standard form (CRLF line endings, quotes only where needed; `.gitattributes` already keeps `output/*.csv` as written). Each ledger append rewrites the whole ledger through a temporary file and one move, instead of adding lines in place. A ledger whose header differs, or that does not end with a line break, is refused and left unchanged. | Accepted as recommended. A crash can then never leave half a line, which fits "do not write wrong data". The ledger is small, so rewriting it costs nothing. |
| O-22 | Ledger line contents: `added` and `removed` lines carry only the code (field, old and new value empty); `initial_load` and `no_changes` carry the row count in `new_value` and an empty code. A key that appears twice, or a previous CSV that lacks a tracked column, stops the run. Changes are listed in code order. | Accepted as recommended. It follows spec section 4.2 literally; the names of removed bodies stay in the CSV's git history. |
| O-23 | Sprint 2 pairing: how do the two engineers talk? | Client chose: directly, session to session, and every agreement, bug or change request also written to each engineer's own log file (outside git), read by the manager at review. Fallback: the log, with the client passing word. |
| O-24 | Sprint 2 pairing: how do they share code? | Client chose: split the pipeline in halves along what each built (A: download and command line; B: check step and runner), each on their own branch, merging the partner's branch to test together; the client merges into `main` after review. |
| O-25 | What does a run do when robots.txt cannot be downloaded (404, 500, no connection)? | Client chose: stop the run, with a clear message; the client investigates. |

## Fix queue

- Later small docs prompt (Low, not bugs): the `CheckResult.detail` docstring example ("page URL"); the `Raises` sections of `read_csv` and `append_ledger` and the `download_pages` docstring do not list `UnicodeDecodeError` / `ValueError`; `check_and_write`'s docstring could mention files that cannot be read as text. Possible wording improvement: suggest re-saving a UTF-16 CSV as UTF-8.

Done: `s00_config_checks` for O-03 and O-04, merged 2026-12-06 as `14309fd`. `s00_config_checks_2` for O-05 to O-07, merged 2026-12-07 as `a0448bb`. `s00_config_checks_3` for O-09 and O-10, merged 2026-12-07 as `cdf3c1c`.

## Session log (newest first)

- 2026-12-07: Client wants to publish the repository on GitHub (public) and earn achievement badges. Manager found every commit carried the personal email as author and committer; client set the global git email to the GitHub noreply address and rewrote all history with `git filter-repo --mailmap` after a mirror backup. Manager checked: no commit on any branch has a non-noreply address, no commit message mentions the old address, `main^{tree}` unchanged (`acaa539`), 45 commits on `main`, 15 branches, clean tree, mailmap file deleted. New `main` is `287d87d`. Advice given on badges: switch to a pull-request workflow (Pull Shark, YOLO, Quickdraw come from real work), bugs as Issues after the first push, no fake PRs or self-starring. Still open before the first push: licence choice, D-001 (`authors`), final `git ls-files` check, GitHub privacy settings (keep email private, block pushes that expose it).
- 2026-12-07: Client fast-forwarded `main` to the records commit `c5effaa` and removed the three pipeline worktrees (manager confirmed with `git worktree list`: only the main folder and the manager's worktree remain). Resume file brought up to date at the client's request: current state, pairing lessons, next step (web phase).
- 2026-12-07: Client merged `fix/pipeline-bad-text-files` into `main` as `59153f0` (parents `7912122` and `1e45e0e`). Manager re-ran the check script on merged `main` in a scratch clone: 4 of 4 PASS, 272 tests. B-001 closed; pipeline prompts and `bug_B-001_pipeline` marked Merged.
- 2026-12-07: `bug_B-001_pipeline` report reviewed against the real branch: one commit `1e45e0e` on `dc54cd6`; exactly `finish.py` and `test_finish.py`, 48 insertions; both hashes match the prompt (`db65e62`, `1b8960c`), so the code equals the manager's trial; message exact, starts with `fix(`, no co-author line; no email in tracked files. The engineer showed the two new tests failing first with `UnicodeDecodeError`. Check script on a scratch clone at `1e45e0e`: 4 of 4 PASS, 272 tests. Pre-commit not re-run by the manager. Noticed items (docstrings, UTF-16 hint) moved to the later small docs prompt.
- 2026-12-07: Both pipeline reports reviewed against the real branches and both pair logs: commits `2cee1ad`, `a908dd1` (A) and `1432266`, `8079e54` (B), plus four `--no-ff` merges; A's branch `dc54cd6` and B's `20954bc` hold the same files; exactly 10 files against `main`; all six given hashes match; all four messages start with `feat(`, no co-author line; no email in tracked files. Code read against every rule of both prompts: all met. Check script on a scratch clone at `dc54cd6`: 4 of 4 PASS, 270 tests. Pre-commit not re-run by the manager. Direct messaging worked both ways; logs agree with the reports. Questions answered: (1) the bad-CSV crash is real (reproduced), logged as B-001 and M-006, with a second path found (the ledger read); (2) `git merge --no-ff --no-edit` counts as the default merge message. Client chose to fix B-001 before merging. Prompt `bug_B-001_pipeline` written and pre-flighted on a scratch branch from `dc54cd6`: 2 new tests fail first, then 272 tests, 4 of 4 PASS; the prompt's code blocks reproduce the trial files byte for byte (`test_finish.py` `db65e62`, `finish.py` `1b8960c`).
- 2026-12-07: Client asked for both engineers to build the pipeline together, then the web part, talking to each other and bringing scope changes to the manager. Logged as D-003. Client chose O-23 to O-25 (direct talk plus logs; split by halves with partner merges; robots.txt failure stops the run). Pipeline prompts written: `s02_pipeline_download_cli` (A: 11 + 4 tests) and `s02_pipeline_finish_runner` (B: 10 + 8 tests), with shared `run_types.py` and identical pairing rules. Pre-flight on a throw-away clone of `main` (`8ade01a`) with trial code, run in the order the engineers will work: 237 baseline; 248 / 247 for part 1, 258 after each merges the other's; 262 / 266 for part 2, 270 after the merges; 4 of 4 PASS each time, no conflicts, both branches end identical. Every embedded file block hashes to its stated value. Found on the way: mypy strict needs `__all__` in `runner.py` to re-export `RunResult`; `dataclasses.replace(**mixed)` fails mypy; one of the manager's draft runner tests was wrong (removing page 2 made the run fall back to the 60-page range) and was fixed before saving. Pre-commit not run by the manager.
- 2026-12-07: Client asked for status and why the MVP takes long. Manager's estimate: about 60% done (all lower modules done; `pipeline`, `cli`, `web` and the first live run remain). Causes given: the scope is a general, strict engine, not a one-off script; the full prompt, pre-flight, review and merge cycle for every task; over-investment in config checks (4 of 11 prompts); 22 separate decision stops; waves run one after another. Manager offered a leaner process for Sprint 2 (no extras, all decisions asked up front, shorter prompts, lighter review for `web`). Client decided: keep the current process.
- 2026-12-07: Wave 3 merged at the client's request: `main` fast-forwarded to `54ea4e6` (`feature/s01_output_files`), then `feature/s01_validation_checks` merged as `20231ba`. Check script on merged `main`: 4 of 4 PASS, 237 tests. Sprint 1 closed. Engineer worktrees not yet removed (engineer sessions may still be open).
- 2026-12-07: `s01_output_files` report reviewed against the real branch: one commit `54ea4e6` on `ebbd333`; exactly the 5 allowed files; both test files hash to the prompt values (`7b949a3`, `e5a1be1`); the package README equals the Step 5 text; message matches the prompt byte for byte, starts with `feat(`, no co-author line; no email in tracked files. `csv_writer.py` and `ledger.py` read against every Step 3 rule: all met. Manager re-ran the check script in a scratch clone: 222 tests alone; with `main` fast-forwarded to `54ea4e6` and `feature/s01_validation_checks` merged on top, no conflicts and 237 tests; 4 of 4 PASS each time. Pre-commit not re-run by the manager. Engineer A's questions answered: (1) `dataclasses.astuple(entry)` is fine: it gives the six values in `LedgerEntry` field order, as Step 3g asks, and the byte-exact ledger test confirms the output; (2) the `CsvFormatError` wording (record columns sorted, expected columns in header order) is fine.
- 2026-12-07: `s01_validation_checks` report reviewed against the real branch: one commit `f477555` on `ebbd333` (current `main`); exactly the 3 allowed files; `tests/test_checks.py` hashes to `d53d557`; message matches the prompt byte for byte, starts with `feat(`, no co-author line; no email in tracked files. `checks.py` read against every Step 3 rule: all met. Manager re-ran the check script in a scratch clone: 4 of 4 PASS, 210 tests. Pre-commit not re-run by the manager. Engineer B's questions answered: (1) a missing column cannot reach `run_checks` (config rules 11 and 12 make `code_column` and `unique_columns` output columns, and `build_records` gives every record every column), and a `KeyError` would still stop the run before anything is written, so no change; (2) a number that is both repeated and out of range belongs in both lists, as the rules say: confirmed. Noted for Sprint 2: the `CheckResult.detail` docstring still says "for example a page URL"; fix it in the pipeline prompt, where page numbers become URLs. Merge waits for the `s01_output_files` review.
- 2026-12-07: Client accepted O-20 to O-22 as recommended. Both wave 3 prompts marked Ready.
- 2026-12-07: Client chose a parallel wave 3 with `output` moved to Engineer A; logged as D-002 (Accepted). Wave 3 prompts written: `s01_validation_checks` (B, 15 tests) and `s01_output_files` (A, 27 tests in 2 files). Pre-flight on a throw-away clone of `main` (`25a4ed6`) with trial implementations: 195 baseline, 210 (B alone), 222 (A alone), 237 together, 4 of 4 PASS each. The code blocks copied out of the saved prompts hash to the stated values. Pre-commit not run by the manager. Found on the way: ruff SIM115 on `NamedTemporaryFile` without `with`; `Path.write_text` adds `\r` before `\r\n` on Windows (two of the manager's own draft tests failed on this and were fixed before the prompts were saved). O-20 to O-22 opened. Files saved in the manager's worktree, not committed.
- 2026-12-07: Leftover wave 2 worktree folders deleted by the manager after the engineer sessions were closed (removal approved earlier by the client). Resume file brought fully up to date at the client's request, with a "How a Sprint 1 prompt is written and run" section for the next chat.
- 2026-12-07: Wave 2 merged at the client's request: `feature/s01_fetching_helpers` as `edc9636`, then `feature/s01_processing_records` as `7f33334` (both merge commits, because `main` had moved). Check script on merged `main`: 4 of 4 PASS, 195 tests. Worktrees unregistered; their folders could not be deleted (in use). M-005 logged.
- 2026-12-07: Wave 2 reports reviewed against the real branches: both start on `ece92cb`; against that base A changed exactly its 8 files (`http_client.py` one line) and B its 3; test files hash to the prompt values; messages exact and start with `feat(` (the M-004 rule worked); no co-author line; no email in tracked files. Code read against every Step 3 rule. Manager re-ran the check script in a scratch clone: 183 (A), 159 (B), 195 (both merged onto `33702f3`, no conflicts). Pre-commit not re-run by the manager. VERIFY 3 failed for both because `main` moved during the wave (M-005). Answers accepted by the client: no rebase needed (merge handles it); B's wording for a `None` source header is fine; A's `run.` names: no change, the pipeline fixes the timestamp format; B's note on column kinds: agreed, config allows only two kinds.
- 2026-12-07: Client accepted O-17 to O-19 as recommended. Both wave 2 prompts marked Ready.
- 2026-12-07: Wave 1 worktrees removed (clean, merged; branches kept). Sprint 1 wave 2 prompts written: `s01_fetching_helpers` (A, 36 tests in 3 files) and `s01_processing_records` (B, 12 tests). Pre-flight on throw-away clones of `main` (`ae52858`) with trial implementations: 147 baseline, 183 / 159 alone, 195 together, 4 of 4 PASS. Found on the way: `RobotFileParser.parse()` works on given text; page 59 has no Next or Last link; ruff RUF001 rejects the Malayalam sign `ം` in a mixed string (avoided in the test); ruff S101 forbids `assert` in `src/` (prompt says so). O-17 to O-19 opened.
- 2026-12-07: Wave 1 merged at the client's request: `main` fast-forwarded to `d916538`, then `feature/s01_parsing_table` merged as `1edd952`. Check script on merged `main`: 4 of 4 PASS, 147 tests. M-004 logged.
- 2026-12-07: Wave 1 reports reviewed against the real branches: both start on `1bdfff6`, change only their 3 allowed files, test files hash to the prompt values, commit messages exact with no BOM and no co-author line, no email in tracked files. Code read against every Step 3 rule. Manager re-ran the check script in a scratch clone: 122 (parsing), 134 (fetching), 147 (both merged, no conflicts). Pre-commit not re-run by the manager. Engineer A's questions answered: no exception chaining needed on the final "gave up" error; an empty charset falls back to UTF-8, as O-15 says. Engineer A amended the first commit to remove a BOM from the message (M-004).
- 2026-12-07: Client accepted O-13 to O-16 as recommended. Both wave 1 prompts marked Ready.
- 2026-12-07: Sprint 1 wave 1 prompts written: `s01_fetching_http_client` (A) and `s01_parsing_table` (B). Both give the full test file (25 and 13 tests) and the expected `git hash-object` of it. Pre-flight on a throw-away copy of `main` (`6ca3e03`) with trial implementations: 109 baseline, 134 / 122 alone, 147 together, ruff, format and mypy strict clean. Traps avoided in the test code: ruff S311 on seeded `random.Random`, ruff RUF036 on union order; a fake adapter skips requests' charset guess, so decoding reads the header itself. `PoliteHttpClient` gains a `clock` parameter for tests. O-13 to O-16 opened.
- 2026-12-07: Client accepted O-12 as recommended (no change for now).
- 2026-12-07: `feature/s00_config_checks_3` fast-forwarded into `main` (`cdf3c1c`); check script 4 of 4 PASS, 109 tests. Review notes committed. Sprint 0 closed.
- 2026-12-07: `s00_config_checks_3` report reviewed against the real files: the three changed files are byte-identical to the manager's pre-flight copy; manager re-ran the check script on the branch (109 tests) and the 19-test filter; LF line endings; exact commit message; no email in tracked files. Pre-commit not re-run by the manager. O-12 opened.
- 2026-12-07: Manager's prompt commit `73c1c9d` fast-forwarded into `main` at the client's request (the uncommitted copy of `RESUME_HERE.md` in the main folder was checked to be contained in the commit, then discarded).
- 2026-12-07: `s00_config_checks_3` prompt written (rules 23 and 24). Pre-flight on a throw-away copy of `main` (`67e0b9e`) in the manager's temporary folder: baseline 90 tests; with the prompt's exact code, 4 of 4 PASS and 109 tests; the `-k` filter selects exactly the 19 new tests; the README replacement text appears exactly twice.
- 2026-12-07: Client accepted O-09 to O-11 as recommended (checks for O-09 and O-10; no change for O-11).
- 2026-12-07: `feature/s00_config_checks_2` fast-forwarded into `main` (`a0448bb`); check script 4 of 4 PASS, 90 tests. Review notes committed.
- 2026-12-07: `s00_config_checks_2` report reviewed against the real files: diff matches the prompt, LF line endings, check script (90 tests), hooks, no email. Test helper constants (`_CSV_LINE` and case lists) and the unwrapped README line accepted. O-09 to O-11 opened.
- 2026-12-06: `s00_config_checks_2` prompt written (rules 20 to 22). Pre-flight: the given constant passes ruff and format; reserved-name cases checked; test filter matches no existing test; baseline 75 tests.
- 2026-12-06: Client accepted O-05 to O-08 as recommended (checks for O-05 to O-07; no change for O-08).
- 2026-12-06: `feature/s00_config_checks` fast-forwarded into `main` (`14309fd`); check script 4 of 4 PASS, 75 tests. Review notes committed.
- 2026-12-06: `s00_config_checks` report reviewed against the real files: diff, LF line endings, check script (75 tests), hooks, no email. SIM300 assert swap accepted; logged as M-003. O-05 to O-08 opened.
- 2026-12-06: `s00_config_checks` prompt written (rules 17 to 19). Pre-flight: baseline 52 tests, replacement strings each appear once in the site file, reserved names equal `ChangeType`.
- 2026-12-06: Manager files committed on `main`.
- 2026-12-06: Client accepted O-01 to O-04 as recommended. D-001 accepted.
- 2026-12-06: Sprint 0 reviewed and accepted. Created this file, `docs/MISTAKES_AND_DRIFTS.md` (M-001, M-002, D-001) and `docs/BUG_LOG.md`. Ledger updated.
- 2026-12-06: Discovery (robots.txt, pages 0 and 59), spec written and approved, `s00_skeleton` prompt written.

## Resume prompt (paste into a new chat)

```text
/sdlc-manager:sdlc-manager You are the manager for lsg-scraper in D:\Study\open_source\scrapper.
Read RESUME_HERE.md, docs/REQUIREMENTS.md, docs/MISTAKES_AND_DRIFTS.md and
docs/prompts/README.md first, then tell me where we are and what is next.
```
