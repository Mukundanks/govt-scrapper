# Resume here

Manager's handoff file for lsg-scraper. Update after every step so a new chat can continue from it.

## Current state (2026-12-07)

- Spec: `docs/REQUIREMENTS.md` v1.0, approved 2026-12-06.
- Sprint 0 (`s00_skeleton`, Engineer A) is merged on `main` as `236ad6c` and was reviewed by the manager. The manager re-ran `uv run python scripts/check.py` (4 of 4 PASS, 52 tests), checked the sample page hashes, the clean tree, and that the client's email is in no tracked file.
- `s00_config_checks` (Engineer A, rules 17 to 19) is merged on `main` as `14309fd` (fast-forward) and was reviewed by the manager. Check script on merged `main`: 4 of 4 PASS, 75 tests.
- `s00_config_checks_2` (Engineer A, rules 20 to 22) is merged on `main` as `a0448bb` (fast-forward) and was reviewed by the manager. Check script on merged `main`: 4 of 4 PASS, 90 tests.
- `s00_config_checks_3` (Engineer A, rules 23 and 24, for O-09 and O-10) is merged on `main` as `cdf3c1c` (fast-forward) and was reviewed by the manager. Check script on merged `main`: 4 of 4 PASS, 109 tests. Sprint 0 is closed.
- Working: the `config` module (loading and 24 checks), tooling, architecture tests, network block in tests.
- Stubs: `fetching`, `parsing`, `processing`, `validation`, `output`, `pipeline`, `web`, `cli` handlers.
- Next: the client decides O-12, then the Sprint 1 prompts (Engineer A: `fetching`; Engineer B: `parsing`, `processing`, `validation`, `output`).

## Locked decisions

See `docs/REQUIREMENTS.md` section 15 (client answers) and section 14 (C-01 to C-05).

## Team and process

- The client runs every engineer instance. The manager writes prompts, reviews reports against the real files, and keeps these records. The manager writes no code.
- Two engineers: Engineer A and Engineer B.
- One prompt, one task. Prompts are saved in `docs/prompts/`, with the ledger in `docs/prompts/README.md`.
- Parallel work: each instance in its own git worktree and branch. Step 1 checks branch, clean tree and HEAD.
- Engineers commit in the terminal so the hooks run. Never `--no-verify`.
- Nobody but the client contacts the live site. The first live run is the client's, from the web UI, after Sprint 2.

## Setup (Windows)

1. Install uv: `py -m pip install --user uv`, then `uv --version` in a new PowerShell window.
2. In `D:\Study\open_source\scrapper`: `uv sync`, then `uv run pre-commit install`.
3. Checks: `uv run python scripts/check.py`.

## Open items (waiting on the client)

Raised by Engineer A under "Noticed but not touched" in `s00_config_checks_3`. The manager's recommendation is in brackets.

| ID | Question |
| --- | --- |
| O-12 | A folder name in `output.directory` that ends with a dot or a space (`data./x`, `data /x`) is accepted. Windows drops the trailing dot or space, so on Windows the files go to `data/x` and on Linux to `data./x`. No wrong data; the real settings file uses `output`. Add a check? (No change for now; add it as a one-line rule if the config checks are touched again.) |

## Closed items

All decided by the client on 2026-12-06, accepting the manager's recommendation. O-05 to O-08 were raised by Engineer A in `s00_config_checks`, and O-09 to O-11 in `s00_config_checks_2` (O-09 to O-11 decided 2026-12-07).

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

## Fix queue

None.

Done: `s00_config_checks` for O-03 and O-04, merged 2026-12-06 as `14309fd`. `s00_config_checks_2` for O-05 to O-07, merged 2026-12-07 as `a0448bb`. `s00_config_checks_3` for O-09 and O-10, merged 2026-12-07 as `cdf3c1c`.

## Session log (newest first)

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
