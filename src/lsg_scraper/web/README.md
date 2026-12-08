# web

Owners: Engineer A (`app.py`) and Engineer B (`templates/index.html`, `static/`, this README), built together in Sprint 2 (drift D-003, client decision O-41).
Sprint: 2
Job: the local web UI: a Flask app and its one page, which starts a run and shows its progress.
May import: `lsg_scraper.pipeline` only. Only `cli` may import it.

## Files

- `app.py`: `create_app` (routes `GET /`, `POST /start`, `GET /status`) and `serve` (127.0.0.1 only, debug off).
- `templates/index.html`: the one page of the UI.
- `static/app.js`: asks `GET /status` every second and shows it; the Start button sends `POST /start`.
- `static/style.css`: the page's styles.

Start it from the project folder with `uv run lsg-scraper ui` (option `--port`, default 5000), then open `http://127.0.0.1:5000/`. Stop it with Ctrl+C.

## Safety (spec section 7, client decision O-44)

- The server listens on `127.0.0.1` only, with Flask debug mode off.
- Only requests whose Host is `127.0.0.1` or `localhost` are answered; any other gets HTTP 400.
- `POST /start` needs the header `X-LSG-Scraper: start`, so another website open in the same browser cannot start a run.
- Every answer carries a Content-Security-Policy that allows only this app's own files. The page therefore has no inline script, no inline event handlers and no files from other websites.
- The page shows text from the site only with `textContent`, never as HTML.

## Web contract

The page and the app agree on exactly this.

### `GET /`

The page, rendered from `templates/index.html` with one variable: `site_ids`, the sorted list of site ids (one per settings file in `sites/`). The page offers them in a drop-down; with none, Start is disabled. The page loads `static/style.css` and `static/app.js` through `url_for('static', ...)`.

### `POST /start`

Request: header `X-LSG-Scraper: start`, header `Content-Type: application/json`, body `{"site_id": "<site id>"}`.

| Answer | When | Body |
| --- | --- | --- |
| 202 | The run started in the background | `{"started": "<site id>"}` |
| 400 | The body is not JSON, or the site id is not one of `site_ids` | `{"error": "Unknown site."}` |
| 403 | The header is missing or has another value | `{"error": "The X-LSG-Scraper header is missing."}` |
| 409 | A run is going | `{"error": "A run is already going."}` |

### `GET /status`

The current run, or the last one until the next Start. Always all of these fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `site_id` | string or null | The site of the run; null before the first run. |
| `state` | string | `idle`, `running`, `succeeded` or `failed`. Start is disabled while it is `running`. |
| `status_text` | string | The current step in plain words, for example `Fetching page 12 of 60`, `Saved` or `Failed: <first line of the reason>`. |
| `pages_done` | number | Pages downloaded so far. |
| `pages_total` | number or null | Total pages, once known. |
| `current_url` | string or null | The page being downloaded now. |
| `rows_collected` | number | Data rows collected. 0 until the check step (drift D-004). |
| `expected_total_rows` | number or null | Expected rows, from the settings; null until the check step. |
| `prefix_counts` | list | One `{"letter", "expected", "found"}` per expected code letter, in settings order; empty until the check step. |
| `columns` | list of strings | The data table's column names, in output order; empty until the check step. |
| `rows` | list of lists of strings | The records, each in `columns` order, sorted and renumbered; empty until the check step. |
| `result_message` | string or null | The full final message (may have several lines): on success the CSV path and the ledger summary; on failure the failed checks and the saved page paths. |
| `checks` | list | After the run: one `{"name", "passed", "expected", "found", "detail"}` per check, in the order they ran; empty before the end and when the run failed before the checks. |

Before the first run the answer is `{"site_id": null, "state": "idle", "status_text": "Waiting", "pages_done": 0, "pages_total": null, "current_url": null, "rows_collected": 0, "expected_total_rows": null, "prefix_counts": [], "columns": [], "rows": [], "result_message": null, "checks": []}`.
