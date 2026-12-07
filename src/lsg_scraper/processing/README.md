# processing

Owner: Engineer B
Sprint: 1
Job: Build values, sort, renumber.
May import: `lsg_scraper.config`, `lsg_scraper.parsing` and `lsg_scraper.processing` only.

## Files

- `records.py`: the `Record` type, `RecordBuildError`, `build_records` and `sort_and_renumber`. Columns are found by header name on every page, and a page without a needed column stops the run. Sorting is plain text order of the sort column; records with equal values keep their page order.
