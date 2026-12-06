# Prompt s00_skeleton: Sprint 0 project skeleton

| Field | Value |
| --- | --- |
| Prompt ID | `s00_skeleton` |
| Sprint | 0 |
| Engineer | Engineer A |
| Branch | `main` (first commit of a new repository) |
| Status | Ready |
| Written by | Manager, 2026-12-06 |
| Spec | `docs/REQUIREMENTS.md` v1.0 (approved 2026-12-06) |

## Before you run this (client only)

1. Install `uv` if `uv --version` does not work in PowerShell. Run `py -m pip install --user uv`, then open a new PowerShell window and check `uv --version`. If `uv` is still not found, use `py -m uv` in its place, or tell the manager.
2. Open a new Claude Code session with `D:\Study\open_source\scrapper` as its working folder, and paste everything below the line.

---

TASK: Create the lsg-scraper project skeleton in `D:\Study\open_source\scrapper`, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` first. It is the approved specification and the source of truth. Sprints are numbered from 0. This is Sprint 0.
- lsg-scraper is a small Python tool that downloads HTML tables from public web pages politely and saves them as a CSV, with a local web UI. The first site is the lsgkerala.gov.in list of local body websites.
- Sprint 0 builds the skeleton only:
  - Tooling, folder layout and docs.
  - The `config` module, fully working with tests.
  - Every other module as stubs: real signatures, type hints and Google-style docstrings, with bodies that raise `NotImplementedError`.
- The client is learning Python and will read all the code. Write clear names, small functions, type hints everywhere, Google-style docstrings, and a short comment wherever the reason is not obvious.
- **Line endings matter here.** The two sample pages in `docs/source_samples/` have CRLF line endings and lines with trailing spaces. Their exact bytes are checked by SHA-256. This machine's Git has `core.autocrlf=true` set system-wide, and the usual pre-commit whitespace hooks rewrite files. Both would change those bytes. The `.gitattributes` and pre-commit `exclude` rules below prevent this. Do not change them.
- **No network access to the target site, ever.** Do not open, fetch, curl or test against `lsgkerala.gov.in` or any other live site. The client does the first live run after Sprint 2. Installing packages with `uv` from PyPI, and pre-commit downloading its hook repositories, are allowed.

DO EXACTLY THIS:

**Step 1. Check the starting state.** Stop and report, changing nothing, if any item differs.
- `D:\Study\open_source\scrapper` contains exactly these 5 files and nothing else (no `.git` folder):
  - `docs/REQUIREMENTS.md`
  - `docs/prompts/README.md`
  - `docs/prompts/s00_skeleton.md`
  - `docs/source_samples/lsgkerala_websites_page_000.html`
  - `docs/source_samples/lsgkerala_websites_page_059.html`
- `python --version` prints `Python 3.15.2`.
- `uv --version` prints a version.
- `git config user.name` prints `Mukundanks`, and `git config user.email` prints something (do not copy the email into any file or into your report).
- SHA-256 of the sample files:
  - `lsgkerala_websites_page_000.html` = `dd1c966f236e9a0916a9ff744596b87b48227d9392303abfb5d5a2c5437832ea`
  - `lsgkerala_websites_page_059.html` = `a35f80111245cf4310160e0ce99e69ef1db5c88ab64b89d4f17f2a69f157c728`

  (PowerShell: `Get-FileHash <file> -Algorithm SHA256`.)

**Step 2. Initialise git and uv.**
- Run `git init -b main`.
- Run `uv init --package --name lsg-scraper --python 3.15` in the existing folder.
  - Keep the `[build-system]` it generates and report what it is.
  - Delete any sample file `uv init` creates that is not in the file list in Step 3 (for example a generated `main.py` or `hello` function), and report what you deleted.
  - Keep `.python-version` (`3.15`).

**Step 3. Create exactly these files and folders** (plus `uv.lock`, which `uv` creates). Content rules follow in Steps 4 to 10.

```text
.gitattributes
.gitignore
.pre-commit-config.yaml
.python-version
README.md
pyproject.toml
uv.lock
scripts/check.py
scripts/README.md
sites/README.md
sites/lsgkerala_websites.toml
output/README.md
src/lsg_scraper/__init__.py
src/lsg_scraper/py.typed
src/lsg_scraper/README.md
src/lsg_scraper/cli.py
src/lsg_scraper/config/__init__.py
src/lsg_scraper/config/README.md
src/lsg_scraper/config/errors.py
src/lsg_scraper/config/models.py
src/lsg_scraper/config/loader.py
src/lsg_scraper/fetching/__init__.py
src/lsg_scraper/fetching/README.md
src/lsg_scraper/fetching/errors.py
src/lsg_scraper/fetching/http_client.py
src/lsg_scraper/fetching/robots.py
src/lsg_scraper/fetching/page_discovery.py
src/lsg_scraper/fetching/page_cache.py
src/lsg_scraper/parsing/__init__.py
src/lsg_scraper/parsing/README.md
src/lsg_scraper/parsing/table_parser.py
src/lsg_scraper/processing/__init__.py
src/lsg_scraper/processing/README.md
src/lsg_scraper/processing/records.py
src/lsg_scraper/validation/__init__.py
src/lsg_scraper/validation/README.md
src/lsg_scraper/validation/checks.py
src/lsg_scraper/output/__init__.py
src/lsg_scraper/output/README.md
src/lsg_scraper/output/csv_writer.py
src/lsg_scraper/output/ledger.py
src/lsg_scraper/pipeline/__init__.py
src/lsg_scraper/pipeline/README.md
src/lsg_scraper/pipeline/progress.py
src/lsg_scraper/pipeline/runner.py
src/lsg_scraper/web/__init__.py
src/lsg_scraper/web/README.md
src/lsg_scraper/web/app.py
src/lsg_scraper/web/templates/index.html
tests/__init__.py
tests/conftest.py
tests/test_package.py
tests/test_architecture.py
tests/test_fixtures.py
tests/test_config_loader.py
tests/fixtures/lsgkerala_websites/page_000.html
tests/fixtures/lsgkerala_websites/page_059.html
```

Copy the two fixture files byte for byte from `docs/source_samples/`:
- `lsgkerala_websites_page_000.html` → `tests/fixtures/lsgkerala_websites/page_000.html`
- `lsgkerala_websites_page_059.html` → `tests/fixtures/lsgkerala_websites/page_059.html`

Use `Copy-Item`, not a read-and-write that could change line endings.

**Step 4. Repository settings files.**

`.gitattributes`, exactly:

```text
# Normalise text files to LF in the repository.
* text=auto eol=lf

# Saved web pages are kept byte for byte (CRLF, trailing spaces). Never convert.
docs/source_samples/** -text
tests/fixtures/** -text

# Generated CSV output is written by Python's csv module. Never convert.
output/*.csv -text
```

`.gitignore` must ignore: `.venv/`, `__pycache__/`, `*.py[cod]`, `.mypy_cache/`, `.ruff_cache/`, `.pytest_cache/`, `build/`, `dist/`, `*.egg-info/`, `.env`, `.env.*`, and `cache/` (downloaded pages, spec section 6). Do **not** ignore `output/`, because the CSV and ledger are committed (spec section 11).

`.pre-commit-config.yaml`:
- Use these exact repositories and revisions. They are the ones that work on this machine in the client's other project:

  ```yaml
  # Saved web pages and generated CSV output must never be rewritten by hooks.
  exclude: ^(docs/source_samples/|tests/fixtures/|output/)

  repos:
    - repo: https://github.com/pre-commit/pre-commit-hooks
      rev: v5.0.0
      hooks:
        - id: end-of-file-fixer
        - id: trailing-whitespace
          args: [--markdown-linebreak-ext=md]
        - id: check-added-large-files
          args: [--maxkb=500]
        - id: check-yaml
        - id: check-toml
        - id: check-merge-conflict
        - id: mixed-line-ending
          args: [--fix=lf]
        - id: detect-private-key

    - repo: https://github.com/gitleaks/gitleaks
      rev: v8.21.2
      hooks:
        - id: gitleaks

    - repo: local
      hooks:
        - id: ruff-lint
          name: ruff lint
          entry: uv run ruff check --force-exclude
          language: system
          types_or: [python, pyi]
        - id: ruff-format
          name: ruff format
          entry: uv run ruff format --force-exclude
          language: system
          types_or: [python, pyi]
        - id: mypy
          name: mypy --strict
          entry: uv run mypy
          language: system
          pass_filenames: false
          types: [python]
  ```

- Add a short comment at the top saying what the file does and how to run it on all files (`uv run pre-commit run --all-files`).

**Step 5. `pyproject.toml`.**
- `[project]`:
  - `name = "lsg-scraper"`, `version = "0.1.0"`, `requires-python = ">=3.12"`, `readme = "README.md"`.
  - A one-line `description`.
  - No licence field (licence is decided later, spec section 2.2).
  - Classifiers: `"Programming Language :: Python :: 3"` and `"Private :: Do Not Upload"`.
- Runtime dependencies (`uv add`): `requests`, `beautifulsoup4`, `flask`. Nothing else.
- Development dependencies (`uv add --dev`): `pytest`, `ruff`, `mypy`, `types-requests`, `pre-commit`. Nothing else.
- Console script: `lsg-scraper = "lsg_scraper.cli:main"`.
- Ruff:

  ```toml
  [tool.ruff]
  target-version = "py312"
  line-length = 100
  src = ["src", "tests", "scripts"]
  extend-exclude = ["docs"]

  [tool.ruff.lint]
  select = ["E", "W", "F", "I", "B", "UP", "N", "D", "S", "SIM", "PTH", "RUF", "C4", "DTZ", "T20"]
  ignore = ["D105", "D107"]

  [tool.ruff.lint.pydocstyle]
  convention = "google"

  [tool.ruff.lint.per-file-ignores]
  "tests/**" = ["S101", "D100", "D101", "D102", "D103", "D104"]
  "scripts/**" = ["T201", "S603"]
  "src/lsg_scraper/cli.py" = ["T201"]
  # Random jitter between requests is politeness, not security, so the
  # "not cryptographically secure" warning does not apply here.
  "src/lsg_scraper/fetching/http_client.py" = ["S311"]

  [tool.ruff.format]
  quote-style = "double"
  line-ending = "lf"
  ```

- mypy:

  ```toml
  [tool.mypy]
  strict = true
  warn_unreachable = true
  explicit_package_bases = true
  mypy_path = "src"
  files = ["src", "tests", "scripts"]
  ```

- pytest:

  ```toml
  [tool.pytest.ini_options]
  minversion = "8.0"
  testpaths = ["tests"]
  addopts = ["--import-mode=importlib", "-ra", "--strict-markers", "--strict-config"]
  xfail_strict = true
  filterwarnings = ["error"]
  ```

**Step 6. `sites/lsgkerala_websites.toml`**, exactly this content (values come from spec sections 3 to 6):

```toml
# Site settings for the lsgkerala.gov.in list of local body websites.
# Field reference and how to update the expected counts: sites/README.md

[site]
id = "lsgkerala_websites"
display_name = "Kerala local body websites (lsgkerala.gov.in)"

[fetch]
first_page_url = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"
# {page_number} is replaced by 0, 1, 2 ... Used only when the Next link is missing.
page_url_template = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C{page_number}"
fallback_first_page = 0
fallback_last_page = 59
next_link_selector = "li.pager__item--next a"
last_link_selector = "li.pager__item--last a"
max_pages = 100
user_agent = "lsg-scraper/0.1"
delay_seconds = 5.0
jitter_seconds = 2.0
timeout_seconds = 30.0
max_retries = 3
retry_backoff_seconds = [10.0, 20.0, 40.0]
retry_after_cap_seconds = 120.0
retry_status_codes = [429, 500, 502, 503, 504]

[table]
selector = "table.responsive-enabled"
expected_headers = ["Slno", "Localbody Name", "Localbody Code", "Website"]
# The site's own serial number column. Must run 1..N with no gaps (spec check 3).
source_serial_header = "Slno"

# Output columns, in order.
# kind = "row_number": renumbered 1..N after sorting.
# kind = "cell_text": the cell's text, placed into the template at {text}.
[[columns]]
name = "Slno"
kind = "row_number"

[[columns]]
name = "Localbody Name"
kind = "cell_text"
source_header = "Localbody Name"
template = "{text}"

[[columns]]
name = "Localbody Code"
kind = "cell_text"
source_header = "Localbody Code"
template = "{text}"

[[columns]]
name = "Website"
kind = "cell_text"
source_header = "Website"
template = "https://{text}/"

[output]
directory = "output"
csv_file_name = "localbody_codes_and_names.csv"
ledger_file_name = "localbody_codes_and_names_ledger.csv"
encoding = "utf-8-sig"
sort_by = "Localbody Code"
ledger_key_column = "Localbody Code"
ledger_key_header = "localbody_code"
timestamp_utc_offset = "+05:30"

# Output column -> ledger change type when that column's value changes.
[output.ledger_tracked_columns]
"Localbody Name" = "name_changed"
"Website" = "website_changed"

[validation]
expected_total_rows = 1200
code_column = "Localbody Code"
code_pattern = "^[BCDGM][0-9]{6}$"
unique_columns = ["Localbody Code"]
required_non_empty_headers = ["Localbody Name", "Localbody Code", "Website"]

# Expected number of rows per first letter of the code.
# B = Block Panchayat, C = Corporation, D = District Panchayat,
# G = Grama Panchayat, M = Municipality.
# When the government adds or promotes a local body, update these
# numbers after checking the official source (see sites/README.md).
[validation.expected_prefix_counts]
B = 152
C = 6
D = 14
G = 941
M = 87
```

**Step 7. The `config` module (fully working).**

`config/errors.py`: `class ConfigError(Exception)`. The message must name the settings file and the key at fault.

`config/models.py`: frozen dataclasses (`@dataclass(frozen=True, slots=True)`), one per TOML table, with these exact names and fields:
- `SiteInfo(id: str, display_name: str)`
- `FetchSettings`: one field per `[fetch]` key, same names. Lists become tuples (`tuple[float, ...]`, `tuple[int, ...]`). Seconds are `float`.
- `TableSettings(selector: str, expected_headers: tuple[str, ...], source_serial_header: str)`
- `ColumnKind(StrEnum)` with `ROW_NUMBER = "row_number"` and `CELL_TEXT = "cell_text"`.
- `ColumnSpec(name: str, kind: ColumnKind, source_header: str | None, template: str | None)`
- `OutputSettings`: one field per `[output]` key, same names. `ledger_tracked_columns: tuple[tuple[str, str], ...]`, kept in file order.
- `ValidationSettings`: one field per `[validation]` key, same names. `expected_prefix_counts: tuple[tuple[str, int], ...]`, kept in file order.
- `SiteConfig(source_path: Path, site: SiteInfo, fetch: FetchSettings, table: TableSettings, columns: tuple[ColumnSpec, ...], output: OutputSettings, validation: ValidationSettings)`

`config/loader.py`:
- `load_site_config(path: Path) -> SiteConfig`
  - Reads the file with `tomllib` (binary mode).
  - Raises `ConfigError` (naming file and key) for:
    - a missing key
    - an unknown key in any table
    - a wrong type (`bool` is not accepted where `int` or `float` is expected; an `int` is accepted where `float` is expected)
    - invalid TOML
  - Then checks, each raising `ConfigError`:
    1. `site.id` matches `^[a-z0-9_]+$`.
    2. `fallback_first_page <= fallback_last_page`, both `>= 0`.
    3. `max_pages >= 1`.
    4. `delay_seconds`, `jitter_seconds` and `retry_after_cap_seconds` are `>= 0`; `timeout_seconds > 0`.
    5. `max_retries >= 0`, and `len(retry_backoff_seconds) == max_retries`.
    6. `page_url_template` contains `{page_number}`.
    7. `expected_headers` has no duplicates; `source_serial_header` is in it.
    8. `columns` is non-empty and column names are unique.
    9. Exactly one column has kind `row_number`. It has no `source_header` and no `template`.
    10. Every `cell_text` column has a `source_header` that is in `expected_headers`, and a `template` whose only replacement field is `{text}`, used at least once. Check with `string.Formatter().parse`.
    11. `sort_by`, `ledger_key_column`, `code_column` and every key of `ledger_tracked_columns` are names of `cell_text` columns.
    12. Every name in `unique_columns` is a column name. Every name in `required_non_empty_headers` is in `expected_headers`.
    13. `code_pattern` compiles with `re.compile`.
    14. `expected_prefix_counts` is non-empty; every key is exactly one uppercase letter; every value is `>= 0`; and the values add up to `expected_total_rows`.
    15. `timestamp_utc_offset` matches `^[+-][0-9]{2}:[0-9]{2}$`.
    16. `ledger_key_header` matches `^[a-z0-9_]+$`.
- `find_site_config(site_id: str, sites_dir: Path) -> Path`
  - Returns `sites_dir / f"{site_id}.toml"`.
  - Raises `ConfigError` if `site_id` does not match `^[a-z0-9_]+$` (this blocks path tricks such as `..`) or if the file does not exist.
- `config/__init__.py` re-exports `ConfigError`, `SiteConfig`, `load_site_config`, `find_site_config` and the model classes, with `__all__`.

**Step 8. Stub modules.**
- Each stub function or method has full type hints, a Google-style docstring (summary, Args, Returns, Raises) that describes what Sprint 1 or 2 must do, and the body `raise NotImplementedError("Sprint <n>: <owner>")`.
- Dataclasses here are real (not stubs).
- Each `__init__.py` has a one-line module docstring.
- Use exactly these names and signatures:

`fetching/errors.py` (real):
- `class FetchError(Exception)`
- `class RobotsDisallowedError(FetchError)`

`fetching/http_client.py` (Sprint 1, Engineer A):
- `class PoliteHttpClient`: `__init__(self, settings: FetchSettings, session: requests.Session | None = None, sleep: Callable[[float], None] = time.sleep, random_source: random.Random | None = None) -> None`
  - The `__init__` stores its arguments; this part is real. It sets:
    - `self._session = session if session is not None else requests.Session()`
    - `self._random = random_source if random_source is not None else random.Random()`
    - `self._last_request_monotonic: float | None = None`
  - `get_text(self, url: str) -> str`: stub. Sends GET with the User-Agent, obeys delay plus jitter, timeout, retries, backoff and `Retry-After` (spec section 6), keeps TLS verification on, and raises `FetchError`.

`fetching/robots.py` (Sprint 1, Engineer A):
- `robots_url_for(url: str) -> str`: stub.
- `class RobotsPolicy`: `__init__(self, robots_txt: str, user_agent: str) -> None` (stub), `is_allowed(self, url: str) -> bool` (stub). The docstring notes that it uses `urllib.robotparser`.

`fetching/page_discovery.py` (Sprint 1, Engineer A):
- `find_next_page_url(html: str, current_url: str, next_link_selector: str) -> str | None`: stub. The docstring notes the href is relative (`?page=...`) and must be joined to `current_url`.
- `find_last_page_url(html: str, current_url: str, last_link_selector: str) -> str | None`: stub.
- `fallback_page_urls(settings: FetchSettings) -> list[str]`: stub.

`fetching/page_cache.py` (Sprint 1, Engineer A):
- `class PageCache`: `__init__(self, cache_root: Path, site_id: str, run_timestamp: str) -> None` (stub), `run_directory` read-only property `-> Path` (stub), `save(self, page_index: int, html: str) -> Path` (stub; file name `page_<nnn>.html`).
- `load_saved_run(run_directory: Path) -> list[tuple[int, str]]`: stub.

`parsing/table_parser.py` (Sprint 1, Engineer B):
- `class TableNotFoundError(Exception)` (real).
- `@dataclass(frozen=True, slots=True) class ParsedTable: headers: tuple[str, ...]; rows: tuple[tuple[str, ...], ...]` (real).
- `parse_table(html: str, table_selector: str) -> ParsedTable`: stub. The docstring says: uses BeautifulSoup with `html.parser`; cell text is the visible text with leading and trailing whitespace removed (spec C-01).

`processing/records.py` (Sprint 1, Engineer B):
- `Record = dict[str, str]` (type alias).
- `build_records(tables: Sequence[ParsedTable], columns: Sequence[ColumnSpec]) -> list[Record]`: stub.
- `sort_and_renumber(records: Sequence[Record], sort_by: str, columns: Sequence[ColumnSpec]) -> list[Record]`: stub.

`validation/checks.py` (Sprint 1, Engineer B):
- `@dataclass(frozen=True, slots=True) class CheckResult: name: str; passed: bool; expected: str; found: str; detail: str` (real).
- `@dataclass(frozen=True, slots=True) class ValidationReport: results: tuple[CheckResult, ...]`, with a real property `passed -> bool` that is true only if every result passed.
- `run_checks(tables: Sequence[ParsedTable], records: Sequence[Record], config: SiteConfig) -> ValidationReport`: stub. The docstring lists spec section 5 checks 1 to 8.

`output/csv_writer.py` (Sprint 1, Engineer B):
- `write_csv_atomically(path: Path, column_names: Sequence[str], records: Sequence[Record], encoding: str) -> None`: stub.
- `read_csv(path: Path, encoding: str) -> list[Record]`: stub.

`output/ledger.py` (Sprint 1, Engineer B):
- `class ChangeType(StrEnum)` (real): `INITIAL_LOAD = "initial_load"`, `ADDED = "added"`, `REMOVED = "removed"`, `NO_CHANGES = "no_changes"`. Column-change types come from the settings file.
- `@dataclass(frozen=True, slots=True) class LedgerEntry: run_timestamp: str; change_type: str; key: str; field: str; old_value: str; new_value: str` (real).
- `compute_changes(previous: Sequence[Record] | None, current: Sequence[Record], output_settings: OutputSettings, run_timestamp: str) -> list[LedgerEntry]`: stub.
- `append_ledger(path: Path, entries: Sequence[LedgerEntry], key_header: str, encoding: str) -> None`: stub.

`pipeline/progress.py` (Sprint 2, Engineer B):
- `class RunState(StrEnum)` (real): `IDLE`, `RUNNING`, `SUCCEEDED`, `FAILED` (values in lowercase).
- `@dataclass(slots=True) class ProgressSnapshot` (real; mutable). Fields:
  - `state: RunState = RunState.IDLE`
  - `status_text: str = "Waiting"`
  - `pages_done: int = 0`
  - `pages_total: int | None = None`
  - `current_url: str | None = None`
  - `rows_collected: int = 0`
  - `expected_total_rows: int | None = None`
  - `prefix_counts_expected: dict[str, int] = field(default_factory=dict)`
  - `prefix_counts_found: dict[str, int] = field(default_factory=dict)`
  - `records: list[Record] = field(default_factory=list)`
  - `result_message: str | None = None`
- `class ProgressReporter(Protocol)`: `def report(self, snapshot: ProgressSnapshot) -> None: ...`

`pipeline/runner.py` (Sprint 2, Engineer B):
- `@dataclass(frozen=True, slots=True) class RunResult: succeeded: bool; message: str; csv_path: Path | None; ledger_entries: tuple[LedgerEntry, ...]; validation: ValidationReport | None` (real).
- `list_site_ids(sites_dir: Path) -> list[str]`: stub.
- `run_site(site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter) -> RunResult`: stub.
- `recheck_saved_run(site_id: str, sites_dir: Path, project_root: Path, run_directory: Path, reporter: ProgressReporter) -> RunResult`: stub.

`web/app.py` (Sprint 2, Engineer A):
- `create_app(sites_dir: Path, project_root: Path) -> Flask`: stub. The docstring lists the routes `GET /`, `POST /start`, `GET /status` and spec section 7.
- `serve(sites_dir: Path, project_root: Path, port: int = 5000) -> None`: stub. The docstring says it binds to `127.0.0.1` only, with debug off.

`web/templates/index.html`: a minimal valid HTML page with title `lsg-scraper` and one line: "Web UI arrives in Sprint 2."

`cli.py` (real argument parser; handlers are stubs):
- `build_parser() -> argparse.ArgumentParser`, with subcommands:
  - `run <site_id>`
  - `recheck <site_id> <run_directory>`
  - `ui [--port PORT]` (default 5000)
- `main(argv: Sequence[str] | None = None) -> int` parses the arguments and calls `_handle_run`, `_handle_recheck` or `_handle_ui`. Each handler is a stub that raises `NotImplementedError("Sprint 2: Engineer B")`. `--help` works.

`src/lsg_scraper/__init__.py`: a module docstring and `__version__ = "0.1.0"`.

**Step 9. Tests (all must pass; no network).**
- `tests/conftest.py`: an `autouse` fixture that replaces `socket.socket.connect` and `socket.create_connection` (with `monkeypatch`) by a function that raises `RuntimeError("Network access is not allowed in tests")`. Add a comment that this enforces spec section 6.
- `tests/test_package.py`: `lsg_scraper.__version__ == "0.1.0"`; `build_parser()` knows the subcommands `run`, `recheck`, `ui`.
- `tests/test_fixtures.py`: both fixture files exist, and their SHA-256 values equal the ones in Step 1.
- `tests/test_architecture.py`: reads every `.py` file under `src/lsg_scraper` with `ast` and checks these import rules (spec section 10):
  1. `config` imports no other `lsg_scraper` module.
  2. Only `pipeline`, `web` and `cli` may import `lsg_scraper.pipeline`.
  3. Only `cli` may import `lsg_scraper.web`. Nothing imports `lsg_scraper.cli`.
  4. `web` imports from `lsg_scraper` only `lsg_scraper.pipeline`.
  5. `fetching`, `parsing` and `output` import from `lsg_scraper` only `lsg_scraper.config`. `output` may also import `lsg_scraper.processing` (for `Record`).
  6. `processing` and `validation` import from `lsg_scraper` only `lsg_scraper.config`, `lsg_scraper.parsing` and `lsg_scraper.processing`.

  Each rule is its own test function with a clear failure message naming the file and the import.
- `tests/test_config_loader.py`:
  - Loads `sites/lsgkerala_websites.toml` and asserts: site id; first page URL; `fallback_last_page == 59`; `delay_seconds == 5.0`; 4 columns in order; the Website template `https://{text}/`; `expected_total_rows == 1200`; prefix counts `B 152, C 6, D 14, G 941, M 87`; `encoding == "utf-8-sig"`.
  - Has at least one failing-case test (using `tmp_path` and a modified copy of the file) for each of: a missing key, an unknown key, a wrong type, a `bool` given for an `int`, invalid TOML, and validation rules 5, 9, 10, 11 and 14 from Step 7.
  - Tests `find_site_config` for a good id, `../evil`, and a missing file.

**Step 10. Documentation.**
- `README.md` (top level), in plain short English:
  - What the tool is.
  - Status: "Sprint 0 skeleton. Not working yet."
  - Requirements: Python 3.12+, `uv`.
  - Setup: `uv sync`, then `uv run pre-commit install`.
  - The check command: `uv run python scripts/check.py`.
  - Planned use: `uv run lsg-scraper ui` and `uv run lsg-scraper run lsgkerala_websites`, marked "from Sprint 2".
  - Where output goes.
  - A section **"Updating the expected counts"** with spec section 8 steps 1 to 5, including the municipality-to-corporation example.
  - Politeness rules in brief.
  - "Licence: not chosen yet."
  - A link to `docs/REQUIREMENTS.md`.
- `sites/README.md`:
  - What a site settings file is.
  - A table of every key with its meaning.
  - The same "Updating the expected counts" steps.
  - How to add a new site (copy the file, change values; only for tables in plain HTML).
- `output/README.md`: what `localbody_codes_and_names.csv` and `localbody_codes_and_names_ledger.csv` are, the ledger columns and change types (spec section 4.2), and that the files appear after the client's first live run.
- `scripts/README.md`: what `check.py` does and how to run it.
- Every package `README.md` contains these lines:
  - `Owner:` with the engineer from Step 8 (`config`: Engineer A; `fetching` and `web`: Engineer A; `parsing`, `processing`, `validation`, `output`, `pipeline`: Engineer B).
  - `Sprint:`
  - `Job:` (one sentence from spec section 10).
  - `May import:` (from the rules in Step 9).
  - `src/lsg_scraper/README.md` lists all modules.
- `scripts/check.py`: runs in order, with `sys.executable -m <tool>`:
  1. `ruff check`
  2. `ruff format --check`
  3. `mypy`
  4. `pytest`

  Every step runs even if an earlier one fails. It prints a summary of PASS or FAIL per step and exits 0 only if all pass. Google-style docstrings throughout, `subprocess.run` with a list (no shell). Optional `--fix` runs `ruff check --fix` and `ruff format` first.

**Step 11. Install hooks and commit.**
- `uv sync`
- `uv run pre-commit install`
- `uv run pre-commit run --all-files`
  - If a hook only fixes whitespace or end-of-file in a file **you** created, re-run until clean.
  - If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
  - If gitleaks reports a finding, stop and report it. Do not add an allowlist.
- `git add -A`
- Commit in the terminal (so hooks run) with the exact message in COMMIT.

DO NOT:
- Do not contact `lsgkerala.gov.in` or any live website for any reason.
- Do not implement any stub from Step 8 beyond what is marked real. Sprint 1 and 2 do that.
- Do not create files or folders not listed in Step 3, apart from `uv.lock`, `.venv/` and the tool caches that `.gitignore` covers.
- Do not edit `docs/REQUIREMENTS.md` or anything in `docs/prompts/` or `docs/source_samples/`.
- Do not add dependencies beyond Step 5.
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit beyond what this prompt gives. No `# type: ignore` and no `# noqa`. If a rule cannot be met, stop and ask in the report.
- Do not use `--no-verify`. Do not add a git remote, push, or create other branches.
- Do not write the client's email into any file or into your report.
- Do not make decisions of your own. If anything is unclear or conflicts with the spec, choose nothing, and list it under Questions in the report.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: all 4 steps PASS. Give the number of tests passed.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `uv run lsg-scraper --help`: shows `run`, `recheck`, `ui`.
4. `uv run python -c "import lsg_scraper; print(lsg_scraper.__version__)"`: prints `0.1.0`.
5. `Get-FileHash tests/fixtures/lsgkerala_websites/*.html -Algorithm SHA256`, and the same for `docs/source_samples/*.html`: all four equal the Step 1 values.
6. `git log --oneline`: exactly one commit.
7. `git status --short`: empty.
8. `git ls-files`: paste the full list. It must not contain `.venv`, `cache/`, `__pycache__` or `.env`.
9. `git check-attr text -- tests/fixtures/lsgkerala_websites/page_000.html docs/source_samples/lsgkerala_websites_page_000.html`: both show `text: unset`.

COMMIT (one commit, exact message):

```text
chore(s00_skeleton): project skeleton, config module, tooling and docs

Sprint 0 skeleton per docs/REQUIREMENTS.md v1.0. Config loader with
validation and tests; all other modules are typed stubs for Sprint 1-2.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. What `uv init` generated: build-system, and the files deleted.
3. Files created: count, and any difference from the Step 3 list.
4. Dependency versions resolved in `uv.lock` (runtime and dev).
5. VERIFY results 1 to 9, each with the pasted output.
6. Hooks that changed files during Step 11, and which files.
7. Commit hash.
8. Questions (anything unclear; nothing decided on your own).
9. Noticed but not touched.
