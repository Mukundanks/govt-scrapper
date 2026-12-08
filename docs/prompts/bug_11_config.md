# Prompt bug_11_config: check `first_page_url` and `max_pages` in the settings (Issue #11)

| Field | Value |
| --- | --- |
| Prompt ID | `bug_11_config` |
| Issue | https://github.com/Mukundanks/govt-scrapper/issues/11 (Low, `bug`; was O-40) |
| Engineer | Engineer A (owner of `config`), fresh session |
| Branch | `fix/11-config-fetch-limits`, from `main`, in its own worktree |
| Status | Ready |
| Written by | Manager, 2026-12-08 |
| Decisions | Client, 2026-12-08: raise O-40 as a Low Issue and fix it with one small prompt |

## Before you run this (client only)

1. Merge the manager's records PR that adds this prompt, then update local `main` and check the prompt is there (both must succeed):

   ```powershell
   git -C D:\Study\open_source\scrapper pull --ff-only origin main
   ```

   ```powershell
   git -C D:\Study\open_source\scrapper ls-files --error-unmatch docs/prompts/bug_11_config.md
   ```

2. Create the worktree (PowerShell). The folder sits next to the project, like every earlier engineer worktree, so the project folder itself stays clean:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b fix/11-config-fetch-limits D:\Study\open_source\scrapper_worktrees\bug_11_config main
   ```

3. Open a new Claude Code session with that folder as its working folder and paste everything below the line.

## Manager pre-flight (2026-12-08, not for the engineer)

Done on a scratch clone of `main` at `17a207b` with exactly the replacements below, applied by script from these same text blocks (each old text occurs once). Baseline: 272 tests, 4 of 4 PASS. With the new tests only: collecting `tests/test_config_loader.py` fails with `ImportError` (no `MAX_PAGES_LIMIT`). With the code too: 102 tests in that file, 281 in all, 4 of 4 PASS; `pre-commit run --all-files` all Passed; 3 files, 77 insertions, 4 deletions; all three files `i/lf`. Facts checked in the code: `PageCache.save` takes indexes 0 to 999 and `download.py` saves page number N at index N - 1, so 1000 pages fit; `download_pages` never downloads more than `max_pages` pages; `config` may import no other `lsg_scraper` module, so the limit is a constant in `config` and a test ties it to `PageCache`. No live site is contacted by any test.

---

TASK: Fix Issue #11 by adding settings rules 25 (`fetch.first_page_url` is an absolute `http` or `https` URL) and 26 (`fetch.max_pages` is at most 1000), with the tests written first, by making exactly the text replacements below, and nothing else.

BACKGROUND:
- Issue #11 (Low): the settings check does not catch a `first_page_url` that is not an absolute `http`/`https` URL, nor a `max_pages` above 1000 (saved page names run from `page_000.html` to `page_999.html`). Both are caught only during the run, from the wrong place, and a too-high `max_pages` can cost up to 1000 requests to the site before the run stops.
- The fix: two rules in `_check_fetch` in `src/lsg_scraper/config/loader.py`, a public constant `MAX_PAGES_LIMIT = 1000`, and the two rows in `sites/README.md`. `config` may not import `fetching` (spec section 10), so a test checks that `PageCache` accepts index `MAX_PAGES_LIMIT - 1` and refuses `MAX_PAGES_LIMIT`.
- The text blocks below show the exact lines, with their leading spaces. Copy them exactly; each ends with a line break. Blank lines inside a block are part of it.

DO EXACTLY THIS:

1. Check the starting state: `uv sync`, then `git status --short` prints nothing; `git branch --show-current` is `fix/11-config-fetch-limits`; `git rev-parse HEAD` equals `git rev-parse main`, and `git rev-parse main` equals `git rev-parse origin/main`; `git ls-files docs/prompts/bug_11_config.md` prints the path; `uv run python scripts/check.py` shows 4 of 4 PASS and `272 passed`. If anything differs, stop and report. Do not fetch, pull or merge to fix it.

2. Tests first. In `tests/test_config_loader.py`, make two replacements.

   a. Replace exactly this text (it appears once):

```text
from lsg_scraper.config.loader import RESERVED_CHANGE_TYPES
```
   with exactly this text:

```text
from lsg_scraper.config.loader import MAX_PAGES_LIMIT, RESERVED_CHANGE_TYPES
from lsg_scraper.fetching.page_cache import PageCache
```
   b. Replace exactly this text (it appears once):

```text
# ---------------------------------------------------------------------------
# find_site_config
```
   with exactly this text (the nine new tests, then the same two lines):

```text
_REAL_FIRST_PAGE_LINE = 'first_page_url = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"'

_RULE_25_REFUSED = [
    "lsgkerala.gov.in/en/website/web",
    "ftp://lsgkerala.gov.in/en/website/web",
    "file:///C:/pages/web.html",
    "https:///en/website/web",
    "",
]


@pytest.mark.parametrize("url", _RULE_25_REFUSED, ids=_RULE_25_REFUSED)
def test_rule_25_first_page_url_must_be_absolute_http_or_https(tmp_path: Path, url: str) -> None:
    path = _write_modified(tmp_path, _REAL_FIRST_PAGE_LINE, f'first_page_url = "{url}"')
    error = _expect_error(path, "fetch.first_page_url")
    assert "absolute http or https URL" in str(error)


def test_rule_25_plain_http_is_accepted(tmp_path: Path) -> None:
    url = "http://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"
    path = _write_modified(tmp_path, _REAL_FIRST_PAGE_LINE, f'first_page_url = "{url}"')
    assert load_site_config(path).fetch.first_page_url == url


def test_rule_26_max_pages_above_the_limit_is_refused(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_pages = 100", f"max_pages = {MAX_PAGES_LIMIT + 1}")
    error = _expect_error(path, "fetch.max_pages")
    assert f"{MAX_PAGES_LIMIT} or less" in str(error)


def test_rule_26_max_pages_at_the_limit_is_accepted(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_pages = 100", f"max_pages = {MAX_PAGES_LIMIT}")
    assert load_site_config(path).fetch.max_pages == MAX_PAGES_LIMIT


def test_rule_26_limit_matches_the_saved_page_names(tmp_path: Path) -> None:
    # Page indexes start at 0, so a run of MAX_PAGES_LIMIT pages saves the
    # last page at index MAX_PAGES_LIMIT - 1, and one more page cannot be saved.
    cache = PageCache(tmp_path, "site", "run")
    cache.save(MAX_PAGES_LIMIT - 1, "<html></html>")
    with pytest.raises(ValueError, match="page_index"):
        cache.save(MAX_PAGES_LIMIT, "<html></html>")


# ---------------------------------------------------------------------------
# find_site_config
```
   `git hash-object tests/test_config_loader.py` must print `a095c8486efa888992d4fd49a315f263a2e3c281`.

3. Show the tests fail first: `uv run pytest -q tests/test_config_loader.py` must fail with an `ImportError` that names `MAX_PAGES_LIMIT`. Paste the last lines in the report. If it fails any other way, or passes, stop and report.

4. In `src/lsg_scraper/config/loader.py`, make five replacements. Each old text appears once.

   a. Replace:

```text
import tomllib
from pathlib import Path, PureWindowsPath
```
   with:

```text
import tomllib
import urllib.parse
from pathlib import Path, PureWindowsPath
```
   b. Replace:

```text
# The one placeholder allowed in a column template.
_TEMPLATE_FIELD = "text"
```
   with:

```text
# The one placeholder allowed in a column template.
_TEMPLATE_FIELD = "text"

# The URL schemes a page may be downloaded from.
_WEB_SCHEMES = frozenset({"http", "https"})

# The most pages one run may download. Saved page names have three digits
# (page_000.html to page_999.html, lsg_scraper.fetching.page_cache), so a run
# can save at most 1000 pages. config may not import fetching (spec section
# 10), so a test checks that the two limits match.
MAX_PAGES_LIMIT = 1000
```
   c. Replace:

```text
    """Rules 2 to 6: page range, limits, waits, retries and URL template."""
```
   with:

```text
    """Rules 2 to 6, 25 and 26: page range, limits, waits, retries and URLs."""
```
   d. Replace:

```text
    if fetch.max_pages < 1:
        raise ConfigError(path, "fetch.max_pages", "must be 1 or more")
```
   with:

```text
    if fetch.max_pages < 1:
        raise ConfigError(path, "fetch.max_pages", "must be 1 or more")

    # Rule 26: no more pages than the saved page names allow.
    if fetch.max_pages > MAX_PAGES_LIMIT:
        raise ConfigError(
            path,
            "fetch.max_pages",
            f"must be {MAX_PAGES_LIMIT} or less (saved page names allow at most "
            f"{MAX_PAGES_LIMIT} pages)",
        )
```
   e. Replace:

```text
    if "{page_number}" not in fetch.page_url_template:
        raise ConfigError(path, "fetch.page_url_template", "must contain {page_number}")
```
   with:

```text
    if "{page_number}" not in fetch.page_url_template:
        raise ConfigError(path, "fetch.page_url_template", "must contain {page_number}")

    # Rule 25: the first page is a web page on a named host.
    parts = urllib.parse.urlsplit(fetch.first_page_url)
    if parts.scheme not in _WEB_SCHEMES or not parts.netloc:
        raise ConfigError(
            path,
            "fetch.first_page_url",
            f"must be an absolute http or https URL, found {fetch.first_page_url!r}",
        )
```
   `git hash-object src/lsg_scraper/config/loader.py` must print `978445bbdafe3726fe40aa4e226c631400c3e4cd`.

5. In `sites/README.md`, make two replacements. Each old text appears once.

   a. Replace:

```text
| `first_page_url` | URL of the first page of the table. |
```
   with:

```text
| `first_page_url` | URL of the first page of the table. Must be an absolute `http` or `https` URL. |
```
   b. Replace:

```text
| `max_pages` | Safety maximum of pages in one run. |
```
   with:

```text
| `max_pages` | Safety maximum of pages in one run, from 1 to 1000 (the limit of saved page names). |
```
   `git hash-object sites/README.md` must print `99cce262d39e11f42464f83f8e97d16a300ece1b`.

6. Run `uv run pytest -q tests/test_config_loader.py` (`102 passed`) and `uv run python scripts/check.py` (4 of 4 PASS, `281 passed`). Stage the three files, run `uv run pre-commit run --all-files` (every hook Passed or Skipped), then commit from Git Bash with `git commit -F - <<'EOF'` ... `EOF`, using the exact message under COMMIT.

DO NOT:
- Do not change any file other than the three named above, and in them nothing but the replacements above. No other rule, message, docstring, code or test changes, even if you find something else to improve (list it under "Noticed but not touched").
- Do not change `fetching`, `pipeline` or any other package. Do not check `page_url_template` or the other URLs (not part of this task).
- Do not loosen any tool setting or add `noqa`. Do not use `--no-verify`. Do not push, fetch, add a remote, open a PR, merge, rebase, amend, or create other branches. If a commit goes wrong, stop and report.
- Do not contact any live website. Do not add a `Co-Authored-By` line to the commit. Do not make decisions of your own; anything unclear is a question in the report.

VERIFY (paste each result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `281 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly the three files; 77 insertions, 4 deletions.
4. `git hash-object tests/test_config_loader.py src/lsg_scraper/config/loader.py sites/README.md`: the three values above, in this order.
5. `git log --format='%h %s' main..HEAD`: one commit; `git log -1 --format=%B HEAD | head -c 4` prints `fix(`; the subject ends with `(#11)`.
6. `git log -1 --format=%ae HEAD` ends with `users.noreply.github.com` (do not paste the address itself; just say yes or no).
7. `git ls-files --eol tests/test_config_loader.py src/lsg_scraper/config/loader.py sites/README.md`: all `i/lf`. `git status --short`: empty.

COMMIT (exact message):

```text
fix(bug_11_config): check first_page_url and max_pages in the settings (#11)

Rule 25: fetch.first_page_url must be an absolute http or https URL.
Rule 26: fetch.max_pages must be at most 1000, the limit of saved page
names. Both were caught only during the run.
```
REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Step 3 result (the tests failing first).
3. Changes per file.
4. VERIFY results 1 to 7.
5. Hooks that changed files, and which files.
6. Commit hash and branch.
7. Questions.
8. Noticed but not touched.
