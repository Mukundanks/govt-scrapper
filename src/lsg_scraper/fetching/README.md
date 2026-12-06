# fetching

Owner: Engineer A
Sprint: 1
Job: HTTP client, robots.txt, delay, retries, saved pages, page discovery.
May import: `lsg_scraper.config` only.

## Files

- `errors.py`: `FetchError` and `RobotsDisallowedError`.
- `http_client.py`: `PoliteHttpClient`, one request at a time with delay, jitter, timeout and retries.
- `robots.py`: `robots_url_for` and `RobotsPolicy` (uses `urllib.robotparser`).
- `page_discovery.py`: find the Next and Last links, and the fallback page URLs.
- `page_cache.py`: `PageCache` saves raw pages under `cache/`; `load_saved_run` reads them back.
