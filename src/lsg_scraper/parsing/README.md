# parsing

Owner: Engineer B
Sprint: 1
Job: Find the table and turn it into rows.
May import: `lsg_scraper.config` only.

## Files

- `table_parser.py`: `parse_table` (BeautifulSoup with `html.parser`), `ParsedTable`, `TableNotFoundError` and `TableShapeError`. The selector must match exactly one `<table>`. Headers come from the first `thead` row (`th` cells) and rows from the `tbody` rows (`td` cells). A row whose cell count differs from the header row stops the run. A cell's text is its visible text with every run of whitespace (spaces, tabs, line breaks, non-breaking spaces) turned into one space and the ends trimmed (spec C-01, changed by client decision O-45).
