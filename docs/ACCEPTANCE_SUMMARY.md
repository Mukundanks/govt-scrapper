# MVP acceptance summary

| Field | Value |
| --- | --- |
| Date | 2026-12-08 |
| Written by | The manager, at the client's request |
| Checked against | Spec [section 13](REQUIREMENTS.md#13-acceptance-criteria-clients-words-in-quotes), on `main` at `2d06ff3` |
| Evidence | The client's first live run (2026-12-08), re-checked on `66762bd` after the Issue #19 fix; the dataset committed in PR #22 (`972dda6`); the tests; CI |

**Result:** all 13 criteria are met. Criteria 6, 7 and 10 are shown by tests, not yet by a live run. Two small gaps, both outside section 13, are listed at the end.

## Criteria

| # | Criterion | Status | Evidence |
| --- | --- | --- | --- |
| 1 | One run collects all 60 pages and writes exactly 1200 rows | Met | Live run: 60 pages, 1200 data rows in `output/localbody_codes_and_names.csv`. |
| 2 | Counts G 941, C 6, M 87, B 152, D 14 | Met | Counted in the committed CSV, and checked by check 5 in the run. |
| 3 | Sorted by Localbody Code, no extra rows | Met | Codes ascending B, C, D, G, M; one header row, 1201 lines. |
| 4 | Slno 1 to 1200 in the new order | Met | Checked row by row in the committed CSV. |
| 5 | Website is `https://<host>/` | Met | Every one of the 1200 values matches. |
| 6 | "Do not write wrong data and it is a must" | Met (tests) | `test_failed_check_writes_nothing`, `test_failed_check_is_a_failed_run`, and the other write-nothing tests in `tests/test_finish.py` and `tests/test_runner.py`. The CSV is written to a temporary file, then moved into place. No live run has failed a check yet. |
| 7 | The ledger records every successful run and every change, by Localbody Code | Met (tests) | Live: one `initial_load` line, 1200, at `2026-12-08T14:23:00+05:30`. The other change types (`added`, `removed`, a changed code shown as removed plus added, `name_changed`, `website_changed`, `no_changes`) are shown by `tests/test_ledger.py` and `tests/test_finish.py`; there has been only one live run. |
| 8 | The web UI shows status, progress, current page, count check and data | Met, with drift D-004 | The client ran the live scrape from the UI. The manager also served the merged UI with a stand-in run: no CSP errors, text shown as text, and a Start request without the safety header refused. D-004 (accepted by the client, O-42): the data table fills in at the check step, not page by page. |
| 9 | robots.txt and politeness; finishes in about 10 minutes | Met | Live run 12:58:33 to 13:05:04 (6.5 minutes), one request at a time. robots.txt, delay, retries and TLS rules are covered by `tests/test_robots.py`, `tests/test_http_client.py` and `tests/test_download.py`. See gap 1 on the User-Agent. |
| 10 | A new site needs only a settings file | Met (by design and tests) | The engine holds no site values: `lsgkerala` appears in `src/` only in help text and docstring examples. Every value comes from `sites/*.toml`, which the 56 tests in `tests/test_config_loader.py` check. `sites/README.md` has "Adding a new site". Not yet proven with a second real site. |
| 11 | "Proper comments and Google style doc strings ..." | Met | ruff with pydocstyle (`D`, `convention = "google"`) and PEP 8 naming (`N`) and mypy strict run in the check script and CI. A README in every package. The manager read each module at review. |
| 12 | Public guide for updating counts | Met | "Updating the expected counts" in `README.md` and in `sites/README.md`. |
| 13 | The check script passes | Met | CI on `main`: lint, format, mypy and pytest (326 tests) 4 of 4 PASS on Windows and Linux; gitleaks finds no leaks. |

## Changes from the approved spec

- **O-45 (2026-12-08):** C-01 changed. Every run of whitespace inside a cell becomes one space, and check 9 ("Clean text") was added. Mistake M-008 records how this was found.
- **Drifts D-001 to D-004:** all accepted by the client (see [MISTAKES_AND_DRIFTS.md](MISTAKES_AND_DRIFTS.md)).

## Gaps found by this review (outside section 13)

1. **User-Agent has no repo link.** Spec section 6 says it becomes `lsg-scraper/0.1 (+<repo URL>)` once the project is published. The repo is public, but `sites/lsgkerala_websites.toml` still says `lsg-scraper/0.1`.
2. **The README is out of date.** It still says "Sprint 0 skeleton. Not working yet." and "Planned use (from Sprint 2)". It also does not show the `recheck` command.

Both are small. The client asked for a fix: prompt [`s02_publish_readme_user_agent`](prompts/s02_publish_readme_user_agent.md) (Engineer A) covers both.

## Optional later work (O-37)

A dependency audit in CI, and Dependabot for the pinned actions and dependencies.
