# Prompt s01_fetching_helpers: robots.txt, page discovery and saved pages

| Field | Value |
| --- | --- |
| Prompt ID | `s01_fetching_helpers` |
| Sprint | 1, wave 2 (runs in parallel with `s01_processing_records`) |
| Engineer | Engineer A |
| Branch | `feature/s01_fetching_helpers`, from `main`, in its own worktree |
| Status | Ready (after the client accepts O-17 and O-18) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, section 6; client decisions O-17 and O-18 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create this engineer's own worktree (a second copy of the project on its own branch, next to the project folder, as in wave 1). Run in PowerShell:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s01_fetching_helpers D:\Study\open_source\scrapper_worktrees\s01_fetching_helpers main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s01_fetching_helpers` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

On a throw-away clone of `main` (`ae52858`) in the manager's temporary folder: baseline 147 passed. The three test files below, with a trial implementation that follows Step 3, gave 36 new tests and 183 passed in total, 4 of 4 PASS (ruff check, ruff format, mypy strict, pytest). With `s01_processing_records` also applied: 195 passed. Checked on the way: `RobotFileParser.parse()` on given text works without `read()` (it marks the rules as loaded), and a rule for `lsg-scraper` applies to the User-Agent `lsg-scraper/0.1`. Page 59 has no Next or Last link. Trap avoided in the test code: ruff RUF001 rejects the Malayalam sign `ം` inside a string that also has Latin letters, so the test uses a word without it. The clones were not committed anywhere.

---

TASK: Implement `robots.py`, `page_discovery.py` and `page_cache.py` in `src/lsg_scraper/fetching/`, with the given test files, a README update and one docstring fix, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` section 6, then the three stub files, `src/lsg_scraper/fetching/errors.py`, `src/lsg_scraper/fetching/http_client.py` (your wave 1 work, merged) and `sites/lsgkerala_websites.toml` (`[fetch]`).
- These helpers are pure: they never download anything. The pipeline (Sprint 2) joins them with `PoliteHttpClient`.
- Another engineer is working at the same time in a different worktree on `processing`. Do not touch any file outside the list in DO NOT.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as you did in `http_client.py`. Small private helpers are welcome. Replace every "Raises: NotImplementedError: Until Sprint 1." with the real Raises section (or remove it where nothing is raised).
- No network access, ever. Do not open, fetch or test against `lsgkerala.gov.in` or any other live site.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\s01_fetching_helpers`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s01_fetching_helpers`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s01_fetching_helpers.md` prints that path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `147 passed`.

**Step 2. Do not create a branch.** The client already created `feature/s01_fetching_helpers` with the worktree. Stay on it.

**Step 3. Implement the three files.** Keep every existing name and signature. Follow these rules exactly; the tests in Step 4 check each one.

a. **`robots.py`**
   - `robots_url_for(url)`: split the URL with `urllib.parse.urlsplit`. If the scheme is not `http` or `https`, or there is no host (`netloc`), raise `ValueError` with a message that contains the word `absolute` and the URL. Otherwise return `urlunsplit((scheme, netloc, "/robots.txt", "", ""))`, which keeps the port and drops the path, query and fragment.
   - `RobotsPolicy.__init__(robots_txt, user_agent)`: make a `urllib.robotparser.RobotFileParser()`, call its `parse(robots_txt.splitlines())`, and keep the parser and the User-Agent. Do not call `read()` or `set_url()`; this class never downloads.
   - `RobotsPolicy.is_allowed(url)`: return the parser's `can_fetch(user_agent, url)`. An empty robots.txt allows everything; that is the standard meaning.

b. **`page_discovery.py`**
   - Write one private helper used by both `find_next_page_url` and `find_last_page_url`:
     1. parse with `BeautifulSoup(html, "html.parser")` and take `soup.select_one(selector)`;
     2. no match: return `None`;
     3. `href = link.get("href")`; if it is not a `str`, or is empty after `.strip()`, return `None`;
     4. `absolute = urllib.parse.urljoin(current_url, href.strip())`;
     5. if `(scheme, netloc)` of `absolute` differs from that of `current_url` (compare with `urlsplit`), raise `FetchError` (from `lsg_scraper.fetching.errors`) with a message that contains the word `leaves` and both URLs (O-17). This also refuses `https` to `http`;
     6. return `absolute`.
   - `fallback_page_urls(settings)`: return `[settings.page_url_template.format(page_number=number) for number in range(settings.fallback_first_page, settings.fallback_last_page + 1)]`.

c. **`page_cache.py`**
   - `PageCache.__init__(cache_root, site_id, run_timestamp)`: both `site_id` and `run_timestamp` must fully match `[A-Za-z0-9][A-Za-z0-9_.-]*` (use a module-level `re.compile` and `fullmatch`). If either does not, raise `ValueError` with a message that contains `plain folder name`, which value is wrong, and the value. Then `run_directory = cache_root / site_id / run_timestamp`, created with `mkdir(parents=True, exist_ok=False)`, so a folder that already exists raises `FileExistsError` and two runs never mix (O-18).
   - `run_directory` property: return that folder.
   - `save(page_index, html)`: `page_index` must be 0 to 999, or raise `ValueError` with a message that contains `page_index`. The file is `run_directory / f"page_{page_index:03d}.html"`. Write it with `path.open("x", encoding="utf-8", newline="")`: mode `"x"` refuses to overwrite a file that exists (`FileExistsError`), and `newline=""` stops Windows from changing line endings, so the file holds exactly the text received (O-18). Return the path.
   - `load_saved_run(run_directory)`: if it is not a folder, raise `FileNotFoundError`. Read every file whose name fully matches `page_([0-9]{3})\.html` (module-level `re.compile`), opened with `encoding="utf-8", newline=""`; ignore other files. Return `(page index, text)` pairs sorted by page index.

d. **One docstring fix in `src/lsg_scraper/fetching/http_client.py`** (carried over from the wave 1 review): in the `__init__` Args, change `random_source: Source of the random jitter. Tests pass a seeded one.` to `random_source: Source of the random jitter. Tests pass a fake one.` Change nothing else in that file.

**Step 4. Create the three test files** with exactly this content (the manager ran them against a trial implementation). Do not change them. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and report.

`tests/test_robots.py`:

```python
"""Tests for reading robots.txt."""

import pytest

from lsg_scraper.fetching.robots import RobotsPolicy, robots_url_for

USER_AGENT = "lsg-scraper/0.1"
LIST_URL = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"

# Shaped like the site's robots.txt as checked on 2026-12-06 (spec section 3).
SITE_ROBOTS = """\
User-agent: *
Disallow: /admin/
Disallow: /search/
Disallow: /user/login
"""


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (LIST_URL, "https://lsgkerala.gov.in/robots.txt"),
        ("https://example.org/a/b?x=1#top", "https://example.org/robots.txt"),
        ("http://example.org:8080/a", "http://example.org:8080/robots.txt"),
    ],
    ids=["site", "path-query-fragment", "port"],
)
def test_robots_url_for(url: str, expected: str) -> None:
    assert robots_url_for(url) == expected


@pytest.mark.parametrize("url", ["/en/website/web", "ftp://example.org/a", "example.org/a"])
def test_robots_url_for_refuses_non_http_urls(url: str) -> None:
    with pytest.raises(ValueError, match="absolute"):
        robots_url_for(url)


def test_list_page_is_allowed() -> None:
    assert RobotsPolicy(SITE_ROBOTS, USER_AGENT).is_allowed(LIST_URL)


def test_disallowed_path_is_refused() -> None:
    policy = RobotsPolicy(SITE_ROBOTS, USER_AGENT)
    assert not policy.is_allowed("https://lsgkerala.gov.in/admin/settings")


def test_rule_for_this_tool_by_name_is_obeyed() -> None:
    # robots.txt names the tool without its version; the rule still applies.
    robots = "User-agent: lsg-scraper\nDisallow: /\n\nUser-agent: *\nDisallow:\n"
    assert not RobotsPolicy(robots, USER_AGENT).is_allowed(LIST_URL)


def test_empty_robots_txt_allows_everything() -> None:
    assert RobotsPolicy("", USER_AGENT).is_allowed(LIST_URL)
```

`tests/test_page_discovery.py`:

```python
"""Tests for finding the pages to download."""

from pathlib import Path

import pytest

from lsg_scraper.config import load_site_config
from lsg_scraper.fetching.errors import FetchError
from lsg_scraper.fetching.page_discovery import (
    fallback_page_urls,
    find_last_page_url,
    find_next_page_url,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "lsgkerala_websites"
SETTINGS = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml").fetch
PAGE_URL = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C{}"


def _fixture(file_name: str) -> str:
    return (FIXTURES_DIR / file_name).read_text(encoding="utf-8")


def _page_with_link(href: str) -> str:
    return f'<ul><li class="pager__item--next"><a href="{href}">Next</a></li></ul>'


def test_next_link_on_first_page() -> None:
    url = find_next_page_url(
        _fixture("page_000.html"), PAGE_URL.format(0), "li.pager__item--next a"
    )
    assert url == PAGE_URL.format(1)


def test_no_next_link_on_last_page() -> None:
    html = _fixture("page_059.html")
    assert find_next_page_url(html, PAGE_URL.format(59), "li.pager__item--next a") is None


def test_last_link_on_first_page() -> None:
    url = find_last_page_url(
        _fixture("page_000.html"), PAGE_URL.format(0), "li.pager__item--last a"
    )
    assert url == PAGE_URL.format(59)


def test_no_last_link_on_last_page() -> None:
    html = _fixture("page_059.html")
    assert find_last_page_url(html, PAGE_URL.format(59), "li.pager__item--last a") is None


@pytest.mark.parametrize("html", ['<a class="x">Next</a>', '<a class="x" href="  ">Next</a>'])
def test_link_without_href_counts_as_no_link(html: str) -> None:
    assert find_next_page_url(html, PAGE_URL.format(0), "a.x") is None


@pytest.mark.parametrize(
    "href",
    ["https://other.example/web?page=1", "//other.example/web", "http://lsgkerala.gov.in/en/web"],
    ids=["other-host", "scheme-relative", "http-not-https"],
)
def test_link_that_leaves_the_site_is_refused(href: str) -> None:
    html = _page_with_link(href)
    with pytest.raises(FetchError, match="leaves"):
        find_next_page_url(html, PAGE_URL.format(0), "li.pager__item--next a")


def test_absolute_link_on_the_same_site_is_accepted() -> None:
    html = _page_with_link(PAGE_URL.format(7))
    assert find_next_page_url(html, PAGE_URL.format(6), "li.pager__item--next a") == (
        PAGE_URL.format(7)
    )


def test_fallback_page_urls() -> None:
    urls = fallback_page_urls(SETTINGS)
    assert len(urls) == 60
    assert urls[0] == SETTINGS.first_page_url
    assert urls[0] == PAGE_URL.format(0)
    assert urls[-1] == PAGE_URL.format(59)
```

`tests/test_page_cache.py`:

```python
"""Tests for saving downloaded pages and reading a saved run back."""

from pathlib import Path

import pytest

from lsg_scraper.fetching.page_cache import PageCache, load_saved_run

SITE_ID = "lsgkerala_websites"
RUN = "2026-12-07T14-30-00"


def test_run_directory_is_created(tmp_path: Path) -> None:
    cache = PageCache(tmp_path / "cache", SITE_ID, RUN)
    assert cache.run_directory == tmp_path / "cache" / SITE_ID / RUN
    assert cache.run_directory.is_dir()


def test_existing_run_directory_is_refused(tmp_path: Path) -> None:
    PageCache(tmp_path, SITE_ID, RUN)
    with pytest.raises(FileExistsError):
        PageCache(tmp_path, SITE_ID, RUN)


@pytest.mark.parametrize("name", ["", "..", "a/b", "a\\b", "C:x", " run"])
def test_unsafe_folder_names_are_refused(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError, match="plain folder name"):
        PageCache(tmp_path, SITE_ID, name)
    with pytest.raises(ValueError, match="plain folder name"):
        PageCache(tmp_path, name, RUN)


def test_save_uses_three_digit_names(tmp_path: Path) -> None:
    cache = PageCache(tmp_path, SITE_ID, RUN)
    assert cache.save(7, "<html>7</html>").name == "page_007.html"
    assert cache.save(59, "<html>59</html>").name == "page_059.html"


def test_page_is_saved_exactly_as_received(tmp_path: Path) -> None:
    html = "<p>line one\nline two\r\nഅടാട്ട്</p>\n"
    path = PageCache(tmp_path, SITE_ID, RUN).save(0, html)
    assert path.read_bytes() == html.encode("utf-8")


def test_saving_a_page_twice_is_refused(tmp_path: Path) -> None:
    cache = PageCache(tmp_path, SITE_ID, RUN)
    cache.save(3, "<html>first</html>")
    with pytest.raises(FileExistsError):
        cache.save(3, "<html>second</html>")


@pytest.mark.parametrize("page_index", [-1, 1000])
def test_page_index_out_of_range_is_refused(tmp_path: Path, page_index: int) -> None:
    with pytest.raises(ValueError, match="page_index"):
        PageCache(tmp_path, SITE_ID, RUN).save(page_index, "<html></html>")


def test_saved_run_reads_back_in_page_order(tmp_path: Path) -> None:
    cache = PageCache(tmp_path, SITE_ID, RUN)
    pages = {10: "<p>ten\r\n</p>", 2: "<p>two</p>", 0: "<p>zero</p>"}
    for page_index, html in pages.items():
        cache.save(page_index, html)
    (cache.run_directory / "notes.txt").write_text("not a page", encoding="utf-8")
    assert load_saved_run(cache.run_directory) == sorted(pages.items())


def test_missing_saved_run_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_saved_run(tmp_path / "no_such_run")
```

**Step 5. Change `src/lsg_scraper/fetching/README.md`.** Only these two edits. Copy the text between the fences exactly.
- At the end of the `page_discovery.py` bullet, add a space and then:

  ```text
  A link that leads to another site, or from `https` to `http`, stops the run.
  ```

- At the end of the `page_cache.py` bullet, add a space and then:

  ```text
  Pages are saved as UTF-8 text with their line endings unchanged. An existing run folder or page file is never overwritten.
  ```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `183 passed`.
- Check that every changed or new file has LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell**, so the message gets no hidden byte-order mark (M-004), and in the terminal so the hooks run. Use a here-document with the exact message in COMMIT: `git commit -F - <<'EOF'`, then the message lines, then `EOF`.

DO NOT:
- Do not change any file other than `src/lsg_scraper/fetching/robots.py`, `src/lsg_scraper/fetching/page_discovery.py`, `src/lsg_scraper/fetching/page_cache.py`, `src/lsg_scraper/fetching/http_client.py` (the one docstring line only), `src/lsg_scraper/fetching/README.md`, and the three new test files.
- Do not change `errors.py`, `pyproject.toml`, `uv.lock` or any other package. `uv sync` must not change `uv.lock`; if it does, stop and report.
- Do not download anything in these files, and do not call `RobotFileParser.read()`.
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `183 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 8 files changed: the 5 files under `src/lsg_scraper/fetching/` named in DO NOT, and the 3 new test files. `http_client.py` shows `1 +-`.
4. `uv run pytest tests/test_robots.py tests/test_page_discovery.py tests/test_page_cache.py -v`: 36 passed. Paste the list of test IDs.
5. `git hash-object tests/test_robots.py tests/test_page_discovery.py tests/test_page_cache.py`: prints, in this order, `320c10082923f343a509ce2f2c7d753207c3ec54`, `84b68868730e4b908a7a1b897f110dc07b4f7efb` and `a83e18b8a9e7d2e55c68b8e985739bb9145f0795`.
6. `git ls-files --eol` for the 8 files: all show `i/lf`.
7. `git log -1 --format=%B | head -c 5` (in Git Bash): prints `feat(`. Then `git log --oneline -2`: your commit on top of `main`'s last commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s01_fetching_helpers): robots.txt rules, page discovery and saved pages

robots.txt is read from given text with urllib.robotparser. Next and Last
links are made absolute and must stay on the same site. Pages are saved as
UTF-8 with line endings unchanged, and nothing is ever overwritten.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
