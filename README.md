# lsg-scraper

A small Python tool that downloads HTML tables from public web pages, politely,
and saves them as a CSV file. It has a simple local web UI that shows a run's
progress. This will be merged with another tool which is in progress.

The first site is the list of local body websites on
[lsgkerala.gov.in](https://lsgkerala.gov.in/en/website/web). More sites can be
added later with a settings file, as long as the table is in the page's plain
HTML. At the moment, the scraper reads only the name, code and website of each
local body.

## Status

Working. The MVP (Sprint 2) was finished on 2026-12-08: the first site's
data is in `output/`.

## Next: Stage 2 (planned, not built yet)

Stage 2 will use the list of 1200 local bodies to find the reports each one
publishes on its own website.

- **First documents:** Annual Financial Statements (AFS), for every year
  available. Other report types come later.
- **Order of work:** district panchayats, municipalities and corporations first,
  then the other local bodies.
- **Output:** a CSV of the documents found, and the downloaded PDFs.
- **Progress:** the web UI will show which of the 1200 local bodies have been
  read.

The websites do not follow one standard. Page names, languages and file
locations differ, and some have no documents. Stage 2 starts with a survey of
these differences.

## Requirements

- Python 3.12 or newer (tested on 3.15.2)
- [uv](https://docs.astral.sh/uv/)

## Setup

```powershell
uv sync
uv run pre-commit install
```

## Check the code

Runs lint (ruff), format check (ruff), type check (mypy) and tests (pytest):

```powershell
uv run python scripts/check.py
```

## Use

Start the local web UI, open <http://127.0.0.1:5000/> in a browser, then
press **Start**:

```powershell
uv run lsg-scraper ui
```

The UI listens on this computer only. Use `--port` to choose another port.

Or run from the command line:

```powershell
uv run lsg-scraper run lsgkerala_websites
```

To check a saved run again without downloading (for example after a fix),
give the folder of its saved pages:

```powershell
uv run lsg-scraper recheck lsgkerala_websites cache/lsgkerala_websites/<run timestamp>
```

## Where output goes

- `output/localbody_codes_and_names.csv`: the data, sorted by Localbody Code.
- `output/localbody_codes_and_names_ledger.csv`: a history of every run and every change.
- `cache/<site id>/<run timestamp>/`: the raw downloaded pages, for troubleshooting.
  Not committed to git.

See [output/README.md](output/README.md).

## Updating the expected counts

The government sometimes adds local bodies, or promotes one (for example a
municipality becomes a corporation). When that happens, a run refuses to save,
because a count no longer matches. This is on purpose: the tool never writes
data it cannot prove is right.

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

## Politeness rules

- One request at a time, never in parallel.
- 5 seconds between requests, plus a random 0 to 2 seconds.
- robots.txt is read at the start of every run and obeyed.
- At most 3 retries, with growing waits, and only for temporary errors.
- TLS certificate checking is always on.
- Tests never contact a live site; they use saved sample pages.

## Licence

MIT. See [LICENSE](LICENSE).

The two saved sample pages (`docs/source_samples/` and `tests/fixtures/lsgkerala_websites/`) are copies of public pages of lsgkerala.gov.in, kept for testing. They are not covered by the MIT licence.

## Authors

Mukundanks, with Claude (Anthropic) as co-author.

## Specification

The full requirements are in [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md).
