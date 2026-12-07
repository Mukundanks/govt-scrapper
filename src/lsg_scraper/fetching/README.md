# fetching

Owner: Engineer A
Sprint: 1
Job: HTTP client, robots.txt, delay, retries, saved pages, page discovery.
May import: `lsg_scraper.config` only.

## Files

- `errors.py`: `FetchError` and `RobotsDisallowedError`.
- `http_client.py`: `PoliteHttpClient`, one request at a time with delay, jitter, timeout and retries. TLS certificate errors and pages that cannot be decoded are final and never retried. Text is decoded with the charset in the `Content-Type` header, or UTF-8 when there is none.
- `robots.py`: `robots_url_for` and `RobotsPolicy` (uses `urllib.robotparser`).
- `page_discovery.py`: find the Next and Last links, and the fallback page URLs. A link that leads to another site, or from `https` to `http`, stops the run.
- `page_cache.py`: `PageCache` saves raw pages under `cache/`; `load_saved_run` reads them back. Pages are saved as UTF-8 text with their line endings unchanged. An existing run folder or page file is never overwritten.
