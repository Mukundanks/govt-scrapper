# Site settings files

Each file in this folder describes one site: where its pages are, how to find
the table, which columns to write, and the checks a run must pass. The file
name is the site id, for example `lsgkerala_websites.toml`.

The engine only reads these settings. Adding a site means adding a file here,
not changing code. The files are TOML and are read with Python's built-in
`tomllib`. Every key is required, unknown keys are refused, and every value is
checked when the file is loaded (see `src/lsg_scraper/config/`).

## Keys

### `[site]`

| Key | Meaning |
| --- | --- |
| `id` | Site id. Only `a-z`, `0-9` and `_`. Must match the file name. |
| `display_name` | Name shown in the UI. |

### `[fetch]`

| Key | Meaning |
| --- | --- |
| `first_page_url` | URL of the first page of the table. Must be an absolute `http` or `https` URL. |
| `page_url_template` | Page URL with `{page_number}`. Used only when the Next link is missing. |
| `fallback_first_page` | First page number of the fallback range. |
| `fallback_last_page` | Last page number of the fallback range (included). |
| `next_link_selector` | CSS selector for the pager's Next link. |
| `last_link_selector` | CSS selector for the pager's Last link. |
| `max_pages` | Safety maximum of pages in one run, from 1 to 1000 (the limit of saved page names). |
| `user_agent` | User-Agent header sent with every request. |
| `delay_seconds` | Wait between two requests. |
| `jitter_seconds` | Extra random wait, from 0 up to this value. |
| `timeout_seconds` | Time limit for one request. |
| `max_retries` | How many times a failed request is tried again. |
| `retry_backoff_seconds` | Wait before each retry. One value per retry. |
| `retry_after_cap_seconds` | Upper limit for a server's `Retry-After` wait. |
| `retry_status_codes` | HTTP status codes that are worth retrying. |

### `[table]`

| Key | Meaning |
| --- | --- |
| `selector` | CSS selector that matches exactly the data table. |
| `expected_headers` | Header names the table must have, in order. |
| `source_serial_header` | The site's own serial number column. Must run 1 to N with no gaps. |

### `[[columns]]` (one block per output column, in order)

| Key | Meaning |
| --- | --- |
| `name` | Column name in the output CSV. |
| `kind` | `row_number` (renumbered 1 to N after sorting) or `cell_text` (text of a source cell). |
| `source_header` | `cell_text` only: the source header to read. |
| `template` | `cell_text` only: how to build the value, with `{text}` for the cell text. Example: `https://{text}/`. |

Exactly one column must be `row_number`.

### `[output]`

| Key | Meaning |
| --- | --- |
| `directory` | Output folder, relative to the project folder. Must be relative (no drive letter, no leading `/` or `\`), and must not contain `..`. No folder in the path may be a Windows device name such as `con` or `nul`. |
| `csv_file_name` | File name of the main CSV. A plain file name: letters, digits, `_`, `.` and `-`, starting and ending with a letter or digit. Not a Windows device name such as `con` or `nul`, with or without an extension. |
| `ledger_file_name` | File name of the update ledger. A plain file name: letters, digits, `_`, `.` and `-`, starting and ending with a letter or digit. Not a Windows device name such as `con` or `nul`, with or without an extension. Must differ from `csv_file_name`, ignoring upper and lower case. |
| `encoding` | Text encoding. `utf-8-sig` is UTF-8 with a BOM, which Excel reads correctly. |
| `sort_by` | Output column to sort by. |
| `ledger_key_column` | Output column used to match rows between runs. |
| `ledger_key_header` | Header of that column in the ledger file. |
| `timestamp_utc_offset` | Time zone of ledger timestamps, for example `+05:30`. |

### `[output.ledger_tracked_columns]`

Each line is `"<output column>" = "<change type>"`. When that column's value
changes between runs, the ledger records the change type, for example
`"Website" = "website_changed"`.

A change type uses only `a-z`, `0-9` and `_`, and must not be one of the
built-in types `initial_load`, `added`, `removed` or `no_changes`. Each change type may be used by only one column.

### `[validation]`

| Key | Meaning |
| --- | --- |
| `expected_total_rows` | Exact number of data rows expected. |
| `code_column` | Output column holding the code. |
| `code_pattern` | Regular expression every code must match. |
| `unique_columns` | Output columns whose values must all be different. |
| `required_non_empty_headers` | Source headers whose cells must never be empty. |

### `[validation.expected_prefix_counts]`

Each line is `<letter> = <count>`: the expected number of rows whose code
starts with that letter. The counts must add up to `expected_total_rows`.

## Updating the expected counts

The government sometimes adds local bodies, or promotes one (for example a
municipality becomes a corporation). When that happens, a run refuses to save,
because a count no longer matches.

1. Run the tool. The UI shows which counts do not match and the numbers found.
2. Check the official source to confirm the change is real (not a scraping fault).
3. Update the expected numbers in the site settings file
   (for example `sites/lsgkerala_websites.toml`, table `[validation.expected_prefix_counts]`,
   and `expected_total_rows` if the total changed).
4. Run again. The ledger records the added or removed local bodies.
5. If publishing, commit the settings change together with the new CSV and
   ledger, and say why in the commit message.

Example: a municipality is promoted to a corporation. Its code changes from
`M...` to `C...`. Check the official notice, then lower `M` by 1 and raise `C`
by 1. The total stays the same. On the next run the ledger shows one `removed`
line (the old `M` code) and one `added` line (the new `C` code).

## Adding a new site

This works only for tables that are in the page's plain HTML (no JavaScript,
no login, no search form).

1. Copy `lsgkerala_websites.toml` to `<new site id>.toml`.
2. Change `[site] id` to the new site id and set `display_name`.
3. Change the URLs, selectors, headers, columns, output file names and checks
   to match the new site.
4. Run the check script. Loading the file reports any missing or wrong key.
