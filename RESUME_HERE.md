# Resume here

Manager's handoff file for lsg-scraper. Update after every step so a new chat can continue from it.

## Current state (2026-12-06)

- Spec: `docs/REQUIREMENTS.md` v1.0, approved 2026-12-06.
- Sprint 0 (`s00_skeleton`, Engineer A) is merged on `main` as `236ad6c` and was reviewed by the manager. The manager re-ran `uv run python scripts/check.py` (4 of 4 PASS, 52 tests), checked the sample page hashes, the clean tree, and that the client's email is in no tracked file.
- Working: the `config` module (loading and 16 checks), tooling, architecture tests, network block in tests.
- Stubs: `fetching`, `parsing`, `processing`, `validation`, `output`, `pipeline`, `web`, `cli` handlers.
- Next: the client commits the `s00_config_checks` prompt and runs it with Engineer A (fix queue item 1), then the Sprint 1 prompts (Engineer A: `fetching`; Engineer B: `parsing`, `processing`, `validation`, `output`).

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

None.

## Closed items

All decided by the client on 2026-12-06, accepting the manager's recommendation.

| ID | Question | Decision |
| --- | --- | --- |
| O-01 | `authors` in `pyproject.toml` (D-001) | Leave it out until the publishing decision. |
| O-02 | `Co-Authored-By` line in engineer commits | No. Prompts give the exact message, with no co-author line. |
| O-03 | `[site] id` must match the file name | Add the check, in one small config prompt before Sprint 1. |
| O-04 | Extra config checks: ledger change-type names (well formed, not a built-in type such as `added`); output folder and file names (relative, no `..`, plain file names) | Add them in the same config prompt as O-03. |

## Fix queue

1. Config prompt for O-03 and O-04 (Engineer A, before Sprint 1): `docs/prompts/s00_config_checks.md`, written 2026-12-06, status Ready.

## Session log (newest first)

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
