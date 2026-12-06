# lsg_scraper

Owner: Engineer A (skeleton); `cli.py` handlers: Engineer B
Sprint: 0 (skeleton); `cli.py` handlers: 2
Job: The package root: version number and command line.
May import: `cli.py` may import any `lsg_scraper` module. Nothing may import `cli.py`.

## Modules

| Module | Job | Owner | Sprint |
| --- | --- | --- | --- |
| `config` | Load and check a site settings file | Engineer A | 0 |
| `fetching` | HTTP client, robots.txt, delay, retries, saved pages, page discovery | Engineer A | 1 |
| `parsing` | Find the table and turn it into rows | Engineer B | 1 |
| `processing` | Build values, sort, renumber | Engineer B | 1 |
| `validation` | The checks in spec section 5 | Engineer B | 1 |
| `output` | CSV writing and the update ledger | Engineer B | 1 |
| `pipeline` | Runs everything in order and reports progress | Engineer B | 2 |
| `web` | Flask app and the one HTML page | Engineer A | 2 |
| `cli.py` | Command line: `run`, `recheck`, `ui` | Engineer B (handlers) | 2 |

The import rules between modules are checked by `tests/test_architecture.py` (spec section 10).
Each module folder has its own README with its owner, job and import rules.
