# lsg-scraper: Requirements Specification (MVP)

| Field | Value |
| --- | --- |
| Status | **APPROVED by the client on 2026-12-06** |
| Version | 1.0 |
| Date | 2026-12-06 |
| Client (decides) | Project owner |
| Manager (plans, reviews, writes prompts; writes no code) | Claude |
| Team | 2 engineers (Engineer A, Engineer B), separate Claude Code instances run by the client |

This document is the source of truth for scope, sprint numbering and acceptance. Sprints are numbered from 0. Any change after approval is recorded as a drift and needs the client's approval.

---

## 1. Purpose

Build a small, readable Python tool that collects tables from public web pages and saves them as a CSV file. It must work for other sites later. The MVP proves the engine on one real site: the list of local body websites on lsgkerala.gov.in.

The MVP is the first step of a larger plan. Code quality, documentation and structure must be good enough to publish.

## 2. Scope

### 2.1 In scope (MVP)

1. A general engine for tables that sit in the plain HTML of a page (no JavaScript needed).
2. One settings file per site that describes the URL, pages, table, columns, sort and checks. Adding a site means adding a settings file, not changing engine code, as long as the site fits item 1.
3. The first site settings file: `lsgkerala_websites` (section 3).
4. Polite downloading (section 6).
5. Hard checks before anything is written (section 5).
6. A CSV output and an update ledger, both committed to git (section 4).
7. A simple local web UI that starts a run and shows its progress and data (section 7).
8. A short public guide on how to update the expected counts when the government changes local bodies (section 8).

### 2.2 Out of scope (MVP)

- Pages built by JavaScript, logins, search or filter forms, POST requests.
- Data that is not in an HTML table.
- Checking that each of the 1200 council websites loads.
- Scheduling, cloud hosting, a public website, databases.
- Choosing a licence (decided later).

## 3. Source facts for the first site (verified 2026-12-06)

The manager checked these with read-only requests on 2026-12-06: robots.txt, page 0 and page 59. Page 59 was also supplied by the client as pasted HTML. Raw copies of pages 0 and 59 are kept in `docs/source_samples/` (section 14, C-05).

| Fact | Value |
| --- | --- |
| Page URL pattern | `https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C<n>` (the query value is `,,,<n>` URL-encoded) |
| Pages | `n` = 0 to 59 (60 pages) |
| Rows per page | 20 (page 0 holds Slno 1 to 20; page 59 holds Slno 1181 to 1200) |
| Total rows | 1200 |
| Data table | `<table class="responsive-enabled">`. The page has 3 other `<table>` elements used for layout, so the selector must name this class. |
| Header | `Slno`, `Localbody Name`, `Localbody Code`, `Website` |
| Website cell | `<a href="http://adatpanchayat.lsgkerala.gov.in/">adatpanchayat.lsgkerala.gov.in</a>` (visible text is the host name) |
| Next link | `li.pager__item--next a` (present on page 0; absent on the last page) |
| Last link | `li.pager__item--last a` points to page `,,,59` on page 0 |
| Rendering | Plain HTML, Drupal 8, charset UTF-8. No JavaScript needed. |
| robots.txt | `User-agent: *`. Disallows admin, search, user/login and election-member paths only. `/en/website/web` is **not** disallowed. No `Crawl-delay`. |
| Terms of use | No terms-of-use, copyright or website-policy link found on the list page. robots.txt is permission to crawl, not a licence to republish. |
| TLS | Certificate passed curl's normal verification. One other HTTP tool rejected it, so Python's behaviour must be tested by the client's first run. Verification is never switched off. |
| Not used | The page has District and Type filter drop-downs (a POST form). Out of scope for the MVP. |

## 4. Output

### 4.1 Main CSV

| Item | Rule |
| --- | --- |
| File | `output/localbody_codes_and_names.csv` |
| Encoding | UTF-8 with BOM |
| Header | `Slno,Localbody Name,Localbody Code,Website` (one header row, no extra rows) |
| Sort | By `Localbody Code`, ascending. This groups the letters alphabetically: B, C, D, G, M. |
| Slno | Renumbered 1 to 1200 in the new sorted order. The site's own Slno is not kept. |
| Localbody Name | As on the site. |
| Localbody Code | As on the site. |
| Website | `https://` + the visible link text + `/`. Example: `adatpanchayat.lsgkerala.gov.in` becomes `https://adatpanchayat.lsgkerala.gov.in/`. Client confirmed this form. |
| Whitespace | Every run of whitespace in a cell (spaces, tabs, line breaks, non-breaking spaces) becomes one space, and whitespace at both ends is removed, so the text reads as the site shows it. (C-01, changed by O-45 on 2026-12-08: the first live run found 14 names with a line break or two spaces inside.) |
| Writing | Only after every check in section 5 passes. Written to a temporary file first, then moved into place, so a failed run never leaves a half-written CSV. |

### 4.2 Update ledger

Keeps a history of every successful run and every change, for future reference.

| Item | Rule |
| --- | --- |
| File | `output/localbody_codes_and_names_ledger.csv`, next to the CSV, UTF-8 with BOM, append only |
| Columns | `run_timestamp`, `change_type`, `localbody_code`, `field`, `old_value`, `new_value` |
| Matching | Rows are matched between the previous CSV and the new data by `Localbody Code`. |
| Change types | `initial_load`, `added`, `removed`, `name_changed`, `website_changed`, `no_changes` |
| First run | One `initial_load` line saying 1200 rows. Not 1200 `added` lines. |
| No change | One `no_changes` line, so every run is recorded. |
| Code changes | A changed code (for example a municipality promoted to a corporation, `M...` to `C...`) shows as one `removed` and one `added` line. |
| Failed run | Nothing is added to the ledger. |
| Timestamp | ISO 8601 in India Standard Time, for example `2026-12-06T14:30:00+05:30` (C-04). |

## 5. Checks (all must pass, or nothing is written)

The client's rule: "do not write wrong data and it is a must." If any check fails, the run stops, no CSV and no ledger line are written, and the UI shows which check failed. The client then investigates.

1. Every page returns the data table with exactly the expected 4 header names.
2. No page returns 0 data rows. If one does, the run stops and reports the page URL and the path of its saved HTML for troubleshooting.
3. The site's own Slno values across all pages are exactly 1 to 1200, with none missing and none repeated. This proves no page was skipped or fetched twice.
4. Total rows = 1200.
5. Count per first letter of `Localbody Code`:

   | Letter | Meaning | Expected |
   | --- | --- | --- |
   | B | Block Panchayat | 152 |
   | C | Corporation | 6 |
   | D | District Panchayat | 14 |
   | G | Grama Panchayat | 941 |
   | M | Municipality | 87 |

6. Every `Localbody Code` is one of the letters above followed by 6 digits (`^[BCDGM][0-9]{6}$`).
7. Every `Localbody Code` is unique.
8. No `Localbody Name`, `Localbody Code` or website text is empty.
9. No value has a line break, tab, other control character or extra spaces (added by O-45, 2026-12-08).

All expected values (total, letter counts, pattern) live in the site settings file, not in the code.

## 6. Downloading and politeness

| Item | Rule |
| --- | --- |
| Order | One request at a time. Never parallel. |
| Delay | 5 seconds between requests, plus a random 0 to 2 seconds. A full run takes about 6 to 7 minutes. The client accepts up to 10 minutes. |
| robots.txt | Read at the start of every run. A disallowed URL is refused and the run stops. |
| Timeout | 30 seconds per request. |
| Retries | At most 3, only for connection errors, timeouts and HTTP 429, 500, 502, 503, 504. Waits grow: 10, 20, 40 seconds. If the server sends `Retry-After`, obey it (capped at 120 seconds). Any other error stops the run. |
| TLS | Certificate verification always on. Never disabled to make a run pass. |
| User-Agent | `lsg-scraper/0.1`. A repo link is added once the project is published (`lsg-scraper/0.1 (+<repo URL>)`). The client's email is never included. |
| Page discovery | Follow the Next link (`li.pager__item--next a`) until there is none, with a safety maximum of 100 pages. If page 0 has no Next link, fall back to the page range in the settings file (0 to 59). |
| Saved pages | Every downloaded page is saved as raw HTML under `cache/<site id>/<run timestamp>/page_<nnn>.html`. Git ignores this folder. Used for troubleshooting and to re-check a run without downloading again. |
| Live site | Engineers and automated tests **never** contact the live site. Tests use saved sample pages. The first live run is done by the client. |

## 7. Web UI

Kept simple. The client wants to see the process.

| Item | Rule |
| --- | --- |
| Start | One command, for example `uv run lsg-scraper ui`, starts a local web page. The client presses **Start**. |
| Access | Bound to `127.0.0.1` only. Not reachable from other computers. Flask debug mode off. |
| Status area | Current state in plain words (for example "Waiting", "Reading robots.txt", "Fetching page 12 of 60", "Checking counts", "Saved", "Failed: <reason>"). |
| Progress | Pages done out of total, and rows collected out of 1200. |
| Current item | The URL of the page being fetched now. |
| Count check | Expected and found count for each letter (B, C, D, G, M) and the total, shown green when they match and red when they do not. |
| Data | A table of Slno, Localbody Name, Localbody Code, Website that fills in as rows arrive. |
| Result | On success: the CSV path and a ledger summary (how many added, removed, changed). On failure: which check failed and the saved HTML path when relevant. |
| One run at a time | Start is disabled while a run is going. |
| Technology | Flask, one HTML page with plain JavaScript that asks the server for status every second. No frontend framework, no external CDN files. |

## 8. Updating expected counts (public guide)

The client asked for this to be visible to the public. The government sometimes adds local bodies or promotes them (for example a municipality to a corporation). When that happens the run refuses, because a count no longer matches.

The README and `sites/README.md` will explain, in plain steps:

1. Run the tool. The UI shows which counts do not match and the found numbers.
2. Check the official source to confirm the change is real (not a scraping fault).
3. Update the expected numbers in the site settings file (for example `sites/lsgkerala_websites.toml`).
4. Run again. The ledger records the added or removed local bodies.
5. If publishing, commit the settings change together with the new CSV and ledger, and say why in the commit message.

## 9. Making it work for other sites

Each site has one settings file in `sites/` (TOML, read with Python's built-in `tomllib`). It holds:

- site id and display name
- first page URL, page URL pattern, fallback page range, Next-link selector, safety maximum
- table selector and expected header names
- output columns: name, source header, and how to build the value (plain text, or a template such as `https://{text}/`)
- sort column and renumbered column
- checks: expected total, expected counts by code prefix, code pattern, unique columns
- output file name and ledger key column

The engine only reads these settings. The first site's values come from section 3.

## 10. Structure and team ownership

Proposed package layout (the Sprint 0 skeleton may refine names; any change is reported):

| Module | Job | Owner |
| --- | --- | --- |
| `config` | Load and check a site settings file | Engineer A (Sprint 0) |
| `fetching` | HTTP client, robots.txt, delay, retries, saved pages, page discovery | Engineer A |
| `parsing` | Find the table and turn it into rows | Engineer B |
| `processing` | Build values, sort, renumber | Engineer B |
| `validation` | The checks in section 5 | Engineer B |
| `output` | CSV writing and the update ledger | Engineer B |
| `pipeline` | Runs everything in order and reports progress; command line | Engineer B |
| `web` | Flask app and the one HTML page | Engineer A |

Rules: lower modules never import `web` or `pipeline`. `web` talks only to `pipeline`. These rules are checked by a test.

## 11. Engineering standards (reused from the LSGD project)

- Python, managed with `uv`. `requires-python = ">=3.12"`, tested on Python 3.15.2 (the client's machine) (C-03).
- A minimal command line besides the UI: `uv run lsg-scraper run lsgkerala_websites`, plus a way to re-check a saved run without downloading (C-02).
- Type hints everywhere. Google-style docstrings. Clear comments. A README in every package folder.
- Standard, readable names (PEP 8). Small functions. Separation of concerns.
- Tools: ruff (lint and format), mypy, pytest, pre-commit, gitleaks secret scanning, one check script that runs them all.
- Engineers commit in the terminal so pre-commit hooks run. `--no-verify` is never used.
- Proposed dependencies, to be approved before any prompt:
  - Runtime: `requests`, `beautifulsoup4` (with Python's built-in `html.parser`, not `lxml`, because Python 3.15 is new and compiled packages may lag), `flask`.
  - Development: `pytest`, `ruff`, `mypy`, `types-requests`, `pre-commit`.
- Sprint 0 must confirm every dependency installs on Python 3.15.2 and stop and report if one does not.
- Git: branch `main`, same commit identity as the LSGD project. No remote and no push until the client says so.
- Committed: code, docs, settings files, test sample pages, `output/` CSV and ledger. Not committed: `cache/`, `.venv`, `.env`.

## 12. Sprint plan

| Sprint | Engineer A | Engineer B |
| --- | --- | --- |
| 0 | Skeleton: `git init`, uv project, folders, empty modules with signatures and docstrings, settings file for `lsgkerala_websites`, tooling, check script, test sample pages | (idle) |
| 1 | `fetching` | `parsing`, `processing`, `validation`, `output` |
| 2 | `web` | `pipeline` and command line, joining all modules |
| After 2 | Client runs the first live scrape from the web UI. Manager reviews the result. | |

Sprint 1 and Sprint 2 instances each work in their own git worktree and branch. The manager reviews every report against the real files before the client merges.

## 13. Acceptance criteria (client's words in quotes)

1. One run collects all 60 pages and writes `output/localbody_codes_and_names.csv` with exactly 1200 data rows.
2. Counts: G 941, C 6, M 87, B 152, D 14.
3. Rows are sorted by Localbody Code, letters alphabetical, with no extra rows.
4. Slno is 1 to 1200 in the new order.
5. Every Website value has the form `https://<host>/`.
6. "Do not write wrong data and it is a must": any failed check leaves the CSV and ledger untouched.
7. The ledger records every successful run and every change, matched by Localbody Code.
8. The web UI shows status, progress, the current page, the count check and the data.
9. The tool follows robots.txt and the politeness rules, and finishes within about 10 minutes.
10. A new site can be added with a settings file only, if its table is in plain HTML.
11. "Proper comments and Google style doc strings, proper readable functions and standard industry accepted notations."
12. The public guide for updating counts exists in the README and `sites/README.md`.
13. The check script (lint, types, tests, secret scan) passes.

## 14. Points confirmed at approval

The client accepted the manager's recommendation on each point on 2026-12-06.

| ID | Question | Decision |
| --- | --- | --- |
| C-01 | Remove leading and trailing whitespace from each cell? | Yes. Inner text unchanged. Changed 2026-12-08 by O-45: every run of whitespace inside a cell becomes one space, and check 9 refuses values that are not clean. |
| C-02 | A simple command-line run besides the UI? | Yes, minimal: `uv run lsg-scraper run lsgkerala_websites`, and re-checking a saved run without downloading. |
| C-03 | Minimum Python version | `requires-python = ">=3.12"`, tested on 3.15.2. |
| C-04 | Time zone for ledger timestamps | India Standard Time (`+05:30`). |
| C-05 | Test sample pages | Both saved by the manager on 2026-12-06 in `docs/source_samples/`. The Sprint 0 prompt copies them into the test sample folder. |

C-05 files (checked by the manager after saving):

| File | Source URL | Rows | Site Slno | Next link | SHA-256 (first 16) |
| --- | --- | --- | --- | --- | --- |
| `lsgkerala_websites_page_000.html` | `https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0` | 20 | 1 to 20 | present | `dd1c966f236e9a09` |
| `lsgkerala_websites_page_059.html` | `https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C59` | 20 | 1181 to 1200 | absent | `a35f80111245cf43` |

## 15. Decisions log (client answers, 2026-12-06)

| Topic | Client's decision |
| --- | --- |
| Project name | `lsg-scraper` |
| Group order | Alphabetical |
| Sort within groups | By Localbody Code |
| Extra rows | None |
| Slno | "sl number is renumbered in the new order", total 1200 |
| Website | `https://` + visible text + `/` ("this is verified") |
| Wrong counts | Do not write. Investigate. Then update expected counts in the settings file. |
| Public guide on counts | Yes, in README or other files, because municipalities are sometimes promoted to corporations |
| CSV name | `localbody_codes_and_names` |
| Encoding | UTF-8 with BOM |
| Ledger | Yes, kept with the CSV, as proposed |
| Versatility | General engine plus settings file per site |
| Pages | Follow Next; if that does not work, loop 0 to 59 |
| UI | Simple, interactive local web UI, as proposed |
| Politeness | As proposed; up to 10 minutes is fine |
| Saved pages | Yes |
| Standards | Same as LSGD project |
| Tests | Use saved sample pages |
| CSV in git | Yes |
| Tooling | `uv` |
| Licence | Later |
| Team | 2 engineers, plan as in section 12 |
| Repo | Git, in `D:\Study\open_source\scrapper`, branch `main`, same identity |
| First live scrape | Done by the client, after the code exists, and watched in the web UI |
| Specification | Approved, with C-01 to C-05 as recommended |
