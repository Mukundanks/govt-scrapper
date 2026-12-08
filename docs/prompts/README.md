# Prompt ledger

Every prompt the manager writes is saved in this folder. The prompt ID is the file name without `.md`. Branch names and commit messages carry the prompt ID, so every commit traces back to its prompt.

Status values: Ready, Running, Done, Reviewed, Merged.

| Prompt ID | Task | Run by | Branch | Commit | Status |
| --- | --- | --- | --- | --- | --- |
| `s00_skeleton` | Sprint 0: project skeleton, config module, tooling, docs | Engineer A | `main` (first commit) | `236ad6c` | Merged (reviewed 2026-12-06) |
| `s00_config_checks` | Sprint 0 follow-up: config rules 17 to 19 (O-03, O-04) | Engineer A | `feature/s00_config_checks` | `14309fd` | Merged (reviewed 2026-12-06) |
| `s00_config_checks_2` | Sprint 0 follow-up: config rules 20 to 22 (O-05, O-06, O-07) | Engineer A | `feature/s00_config_checks_2` | `a0448bb` | Merged (reviewed 2026-12-07) |
| `s00_config_checks_3` | Sprint 0 follow-up: config rules 23 and 24 (O-09, O-10) | Engineer A | `feature/s00_config_checks_3` | `cdf3c1c` | Merged (reviewed 2026-12-07) |
| `s01_fetching_http_client` | Sprint 1 wave 1: `PoliteHttpClient.get_text` (waits, retries, TLS, decoding) | Engineer A | `feature/s01_fetching_http_client` (worktree) | `d916538` | Merged (reviewed 2026-12-07) |
| `s01_parsing_table` | Sprint 1 wave 1: `parse_table` (headers and rows of the data table) | Engineer B | `feature/s01_parsing_table` (worktree) | `16cf673` (merge `1edd952`) | Merged (reviewed 2026-12-07) |
| `s01_fetching_helpers` | Sprint 1 wave 2: `robots.py`, `page_discovery.py`, `page_cache.py` (and one docstring fix) | Engineer A | `feature/s01_fetching_helpers` (worktree) | `76896c1` (merge `edc9636`) | Merged (reviewed 2026-12-07) |
| `s01_processing_records` | Sprint 1 wave 2: `build_records`, `sort_and_renumber` | Engineer B | `feature/s01_processing_records` (worktree) | `2d7b93e` (merge `7f33334`) | Merged (reviewed 2026-12-07) |
| `s01_validation_checks` | Sprint 1 wave 3: `run_checks` (the checks of spec section 5) | Engineer B | `feature/s01_validation_checks` (worktree) | `f477555` (merge `20231ba`) | Merged (reviewed 2026-12-07) |
| `s01_output_files` | Sprint 1 wave 3: `csv_writer.py` and `ledger.py` (D-002: built by Engineer A) | Engineer A | `feature/s01_output_files` (worktree) | `54ea4e6` | Merged (reviewed 2026-12-07) |
| `s02_pipeline_download_cli` | Sprint 2 pipeline (paired, D-003): `download.py`, `run` and `recheck` in `cli.py` | Engineer A | `feature/s02_pipeline_download_cli` (worktree) | `2cee1ad`, `a908dd1` (merged into `main` through `fix/pipeline-bad-text-files`, merge `59153f0`) | Merged (reviewed 2026-12-07) |
| `s02_pipeline_finish_runner` | Sprint 2 pipeline (paired, D-003): `finish.py`, `runner.py`, pipeline README | Engineer B | `feature/s02_pipeline_finish_runner` (worktree) | `1432266`, `8079e54` (merged into `main` through `fix/pipeline-bad-text-files`, merge `59153f0`) | Merged (reviewed 2026-12-07) |
| `s02_publish_licence_authors` | Before the first public push: MIT `LICENSE`, `license` and `authors` in `pyproject.toml`, README licence and authors sections | Engineer A | `feature/s02_publish_licence_authors` (worktree) | `9e8a2b5` (fast-forward; first public push) | Merged (reviewed 2026-12-07) |
| `bug_B-001_pipeline` | Bug B-001: a CSV or ledger that is not valid text fails the run instead of crashing it (2 tests) | Engineer B (fresh session) | `fix/pipeline-bad-text-files` (worktree, from `dc54cd6`) | `1e45e0e` (merge `59153f0`) | Merged (reviewed 2026-12-07) |
| `s02_ci_workflow` | GitHub Actions CI: check script on Windows and Linux, gitleaks on the full history (O-35 to O-38) | Engineer A | `feature/s02_ci_workflow` (worktree, from `b871876`) | `01b52b0` (PR #5, merge `b784e03`) | Merged (reviewed 2026-12-08; first CI run green on Windows and Linux) |
| `docs_3_docstrings` | Issue #3: bring five docstrings up to date (docstrings only) | Engineer A | `fix/3-docstrings` (worktree, from `bec1699`) | `fdaab40` (PR #8, merge `900910e`) | Merged (reviewed 2026-12-08; closed Issue #3) |
| `bug_11_config` | Issue #11 (was O-40): settings rules 25 (`first_page_url` absolute `http`/`https`) and 26 (`max_pages` at most 1000), 9 tests | Engineer A (fresh session) | `fix/11-config-fetch-limits` (worktree, from `9b18c80`) | `1a7efbd` (PR #14, merge `376ef6c`) | Merged (reviewed 2026-12-08; Issue #11 closed by hand, the PR had no `Fixes #11`) |
| `s02_web_server_cli` | Sprint 2 web (paired, D-003, O-41): Flask app `web/app.py` (routes, background run, `/status`, O-44 safety, `serve`) and the `ui` command; 28 tests | Engineer A | `feature/s02_web_server_cli` (worktree; becomes the PR) | `cc6e513` (merge of B `4f979f1`) | Merged (PR #17, merge `6ccd0ec`; reviewed 2026-12-08) |
| `s02_web_page` | Sprint 2 web (paired, D-003, O-41): page, `static/app.js`, `static/style.css`, `web` README with the web contract; 11 tests | Engineer B | `feature/s02_web_page` (worktree; stays local) | `f06b904` (reaches `main` through A's branch) | Merged (PR #17, merge `6ccd0ec`; reviewed 2026-12-08) |
| `bug_19_parsing` | Issue #19 (O-45): one space for whitespace inside cells, and check 9 "Clean text"; 6 new tests | Engineer B (fresh session) | `fix/19-parsing-whitespace` (worktree, from `5cff5f2`) | `49f9665` (PR #21, merge `66762bd`) | Merged (reviewed 2026-12-08; closed Issue #19) |
| `s02_publish_readme_user_agent` | Acceptance gaps 1 and 2: repo link in the User-Agent (spec section 6), README Status and usage up to date with `recheck`; 1 changed test | Engineer A (fresh session) | `feature/s02_publish_readme_user_agent` (worktree, from `d221957`) | `850fd2f` (PR #26, merge `80eb80d`) | Merged (reviewed 2026-12-08) |
