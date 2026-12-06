# web

Owner: Engineer A
Sprint: 2
Job: Flask app and the one HTML page.
May import: `lsg_scraper.pipeline` only. Only `cli` may import it.

## Files

- `app.py`: `create_app` (routes `GET /`, `POST /start`, `GET /status`) and `serve` (127.0.0.1 only, debug off).
- `templates/index.html`: the one page of the UI.
