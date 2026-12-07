# output

Owner: Engineer A (moved from Engineer B by drift D-002)
Sprint: 1
Job: CSV writing and the update ledger.
May import: `lsg_scraper.config` and `lsg_scraper.processing` (for `Record`) only.

## Files

- `csv_writer.py`: `CsvFormatError`, `write_text_atomically` (temporary file in the same folder, then one move), `write_csv_atomically` and `read_csv`. CSV files use the `csv` module's standard form: CRLF line endings, quotes only where needed.
- `ledger.py`: `LedgerError`, `ChangeType`, `LedgerEntry`, `compute_changes` and `append_ledger`. Rows are matched by the key column; a repeated key or a missing column stops the run. Each append rewrites the whole ledger through `write_text_atomically`.
