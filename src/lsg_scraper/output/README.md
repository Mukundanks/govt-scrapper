# output

Owner: Engineer B
Sprint: 1
Job: CSV writing and the update ledger.
May import: `lsg_scraper.config` and `lsg_scraper.processing` (for `Record`) only.

## Files

- `csv_writer.py`: `write_csv_atomically` (temporary file, then move) and `read_csv`.
- `ledger.py`: `ChangeType`, `LedgerEntry`, `compute_changes` and `append_ledger`.
