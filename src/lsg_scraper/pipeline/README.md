# pipeline

Owner: Engineer B
Sprint: 2
Job: Runs everything in order and reports progress; command line.
May import: any `lsg_scraper` module except `lsg_scraper.web` and `lsg_scraper.cli`. Only `pipeline`, `web` and `cli` may import it.

## Files

- `progress.py`: `RunState`, `ProgressSnapshot` and the `ProgressReporter` protocol.
- `runner.py`: `RunResult`, `list_site_ids`, `run_site` and `recheck_saved_run`.
