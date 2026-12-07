# pipeline

Owners: Engineer A (`download.py`) and Engineer B (`finish.py`, `runner.py`), built together in Sprint 2 (drift D-003). `run_types.py` is shared.
Sprint: 2
Job: Runs everything in order and reports progress; command line.
May import: any `lsg_scraper` module except `lsg_scraper.web` and `lsg_scraper.cli`. Only `pipeline`, `web` and `cli` may import it.

## Files

- `progress.py`: `RunState`, `ProgressSnapshot` and the `ProgressReporter` protocol.
- `run_types.py`: `TextGetter`, `RunPage` and `RunResult`, the types the steps hand to each other.
- `download.py`: `download_pages`. Reads robots.txt (a failure stops the run), then follows the Next links (or the fallback page range) and saves every page as it arrives.
- `finish.py`: `check_and_write`. Reads every table, runs every check, and writes the CSV and the ledger only if all checks pass.
- `runner.py`: `list_site_ids`, `run_site` and `recheck_saved_run`. Joins the two steps, makes the run timestamps, and turns every error into a failed `RunResult`.
