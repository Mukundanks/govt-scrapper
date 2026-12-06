# Output

This folder holds the results of successful runs. Both files are committed to
git. They appear after the client's first live run (after Sprint 2).

Both files are UTF-8 with a BOM, so Excel opens them with the right encoding. They are written only when every check passes; a failed run leaves
them untouched.

## `localbody_codes_and_names.csv`

The list of Kerala local bodies and their websites.

| Column | Meaning |
| --- | --- |
| `Slno` | 1 to N in this file's order (the site's own number is not kept). |
| `Localbody Name` | As on the site. |
| `Localbody Code` | As on the site. Rows are sorted by this column. |
| `Website` | `https://` + the website's host name + `/`. |

## `localbody_codes_and_names_ledger.csv`

A history of every successful run and every change. New lines are added at
the end; old lines are never changed.

| Column | Meaning |
| --- | --- |
| `run_timestamp` | When the run happened, ISO 8601 in India Standard Time, e.g. `2026-12-06T14:30:00+05:30`. |
| `change_type` | What happened (see below). |
| `localbody_code` | The local body the line is about. Rows are matched between runs by this code. |
| `field` | The column that changed, for a column change. |
| `old_value` | The value before. |
| `new_value` | The value after. |

Change types:

| Change type | Meaning |
| --- | --- |
| `initial_load` | First run. One line giving the number of rows, not one line per row. |
| `added` | A code that was not in the previous CSV. |
| `removed` | A code that is no longer on the site. |
| `name_changed` | The Localbody Name of a code changed. |
| `website_changed` | The Website of a code changed. |
| `no_changes` | Nothing changed. Written so that every run is recorded. |

A changed code (for example a municipality promoted to a corporation, `M...`
to `C...`) shows as one `removed` line and one `added` line.
