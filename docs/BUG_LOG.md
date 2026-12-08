# Bug log

Every bug is recorded here with the next ID (B-001, B-002, ...). Nothing is deleted; corrections go under the entry. Since 2026-12-08 (O-31 to O-34) new bugs are tracked only as GitHub Issues at https://github.com/Mukundanks/govt-scrapper/issues: this log is history and gets no new rows. The Issue number replaces the B-ID in prompt IDs, branch names and commit messages (see "Issue flow" in `RESUME_HERE.md`). The severity scale below is still used in each Issue's body.

Severity: Critical (wrong data could be written or published, or a security weakness), High (a check fails, the build is blocked or a module cannot be used), Medium (wrong result with a workaround), Low (cosmetic, wording or docs).

Status: Open, Fix in progress, Fixed, Closed, Won't fix.

| ID | Date found | Owner module | Severity | Summary | Found at commit | Fix prompt | Fix commit | Issue | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

| B-001 | 2026-12-07 | `pipeline` (`finish.py`, Engineer B) | Medium | A previous CSV or an existing ledger that is not valid text in the settings' encoding makes the run raise `UnicodeDecodeError` (a traceback) instead of returning a failed result. Nothing wrong is written. | `dc54cd6` (pipeline branches, before merge) | `bug_B-001_pipeline` | `1e45e0e` (merge `59153f0`) | | Closed (reviewed and merged 2026-12-07) |

### B-001 details

- Found by: Engineer A, while reviewing Engineer B's `finish.py` in the paired pipeline work; Engineer B agreed. Both left the code unchanged and reported it as a question. The manager reproduced it (`read_csv` on bytes `ÿþ...` raises `UnicodeDecodeError`, a subclass of `ValueError`) and found a second path in pre-flight: `append_ledger` reads the existing ledger the same way, after the CSV has been written.
- Expected: a failed `RunResult` that names the file, as for every other bad file (spec: a failed run is a result, not an exception).
- Actual: `UnicodeDecodeError` escapes `check_and_write`, and then `run_site` and `recheck_saved_run`, whose `check_and_write` call is outside their `try`.
- Cause: the `s02_pipeline_finish_runner` prompt, Step 3e, listed only `CsvFormatError`, `LedgerError` and `OSError` (manager prompt gap, M-006).
- Fix: catch only `UnicodeDecodeError` (not all of `ValueError`) at both places in step e, with a message naming the file and encoding; two new tests, written to fail first. The client chose to fix it before the pipeline is merged into `main`.
