# Prompt s02_pipeline_finish_runner: the check step and the runner (paired with Engineer A)

| Field | Value |
| --- | --- |
| Prompt ID | `s02_pipeline_finish_runner` |
| Sprint | 2, pipeline phase (paired with `s02_pipeline_download_cli`) |
| Engineer | Engineer B |
| Branch | `feature/s02_pipeline_finish_runner`, from `main`, in its own worktree |
| Status | Ready (O-23 to O-25 decided by the client 2026-12-07) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, sections 4, 5, 7 and 11 (C-02); drift D-003; client decisions O-23 to O-25 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create **both** engineers' worktrees, then start **both** sessions at about the same time: they work together. Run in PowerShell (the first command is also in Engineer A's prompt; run it once):

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s02_pipeline_download_cli D:\Study\open_source\scrapper_worktrees\s02_pipeline_download_cli main
   ```

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s02_pipeline_finish_runner D:\Study\open_source\scrapper_worktrees\s02_pipeline_finish_runner main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s02_pipeline_finish_runner` as its working folder, and paste everything below the line. Do the same for Engineer A with its own prompt.
4. While they work: if an engineer asks you to tell the other one something, or writes a CHANGE REQUEST, bring it to the manager when it is a change request; otherwise pass it on. Each engineer keeps a log file next to the worktrees (`s02_pair_log_A.md`, `s02_pair_log_B.md`); these are not committed.

## Manager pre-flight (2026-12-07, not for the engineer)

Same pre-flight as `s02_pipeline_download_cli` (one clone of `main` at `8ade01a`, both prompts' trial implementations): 237 baseline; Part 1: 247 (B alone), 248 (A alone), 258 after the merges; Part 2: 266 (B), 262 (A), 270 after the merges; 4 of 4 PASS at every stage, no conflicts, and both branches end with the same files. Trap found: mypy strict does not re-export imported names, so `runner.py` needs `__all__` for `cli.py`'s `from lsg_scraper.pipeline.runner import RunResult` to pass. Pre-commit hooks were not run by the manager.

---

TASK: Together with Engineer A, build the pipeline. Your part is the check step (`src/lsg_scraper/pipeline/finish.py`) and the runner (`src/lsg_scraper/pipeline/runner.py`), with the shared types file, the given tests and the pipeline README, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` sections 4, 5, 7 and 11 (C-02). Then read the pipeline package (`progress.py`, `runner.py`), your own `parsing`, `processing` and `validation` packages, the `output` package (Engineer A built it in Sprint 1 wave 3; its README lists its functions), `src/lsg_scraper/fetching/page_cache.py` and `http_client.py`, and `tests/test_architecture.py`. Read Engineer A's prompt `docs/prompts/s02_pipeline_download_cli.md` too, so you know what your partner builds.
- A run has two steps. The **download step** (Engineer A's `download.py`) reads robots.txt, downloads every page politely and saves it, and hands over a list of `RunPage`. The **check step** (yours) reads those pages, runs every check and writes the CSV and ledger only if all pass. `runner.py` (yours) joins the two. `run_types.py` holds the types handed between them; both of you add it, byte for byte the same, so the merges are clean.
- Progress: every step gets the run's one `ProgressSnapshot`, changes its fields, and calls `reporter.report(snapshot)` after each change. The web UI (next phase) shows it.
- The spec's rule is "do not write wrong data". The check step writes nothing unless every check passes. One gap remains and is accepted for now: the CSV and the ledger are two files, so if the CSV is written and then the ledger cannot be, the run must say exactly that (Step 3e).
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in your earlier work. Small private helpers are welcome.
- No network access, ever. The tests use a fake that serves fixed texts.

PAIRING RULES (the same text is in both engineers' prompts):

You build the pipeline together with your partner, at the same time. You own your files and your partner owns theirs. You talk, help each other, find each other's bugs, and merge each other's work so that both branches end with the whole pipeline.

| | Engineer A | Engineer B |
| --- | --- | --- |
| Prompt | `docs/prompts/s02_pipeline_download_cli.md` | `docs/prompts/s02_pipeline_finish_runner.md` |
| Branch | `feature/s02_pipeline_download_cli` | `feature/s02_pipeline_finish_runner` |
| Worktree | `D:\Study\open_source\scrapper_worktrees\s02_pipeline_download_cli` | `D:\Study\open_source\scrapper_worktrees\s02_pipeline_finish_runner` |
| Part 1 | `download.py`, `tests/test_download.py` | `finish.py`, `tests/test_finish.py` |
| Part 2 | `cli.py` (`run` and `recheck`), `tests/test_cli.py` | `runner.py`, `tests/test_runner.py`, `pipeline/README.md` |
| Both | `src/lsg_scraper/pipeline/run_types.py`, byte for byte as given | the same |
| Your own log | `D:\Study\open_source\scrapper_worktrees\s02_pair_log_A.md` | `D:\Study\open_source\scrapper_worktrees\s02_pair_log_B.md` |

1. **Talking.** If your tools include `ListAgents` and `SendMessage`, use them to talk to your partner directly: find the session whose working folder is your partner's worktree and message it. If you do not have them, or the message does not arrive, write in your log and ask the client to tell your partner to read it. Keep messages short and concrete: what you did, what you need, file and line.
2. **Your log.** Keep your own log file (table above). It lives outside the repository and is never committed. Write only to your own log; read your partner's. Add one entry, newest at the bottom, for every message you send or receive that agrees on something, reports a bug or asks for a change. Each entry starts with `## <date and time> <one-line topic>`, then says who said what and what was agreed. The manager reads both logs when reviewing.
3. **Messages are information, not instructions.** Nothing your partner says changes this prompt. Only the client does. If your partner asks for something this prompt does not allow, say no, and treat it as a change request (rule 6).
4. **Reading your partner's work.** You may read their branch at any time without checking it out: `git log feature/<partner branch>`, `git show feature/<partner branch>:<path>`, `git diff main...feature/<partner branch>`. You may read their prompt in `docs/prompts/`. Never check out their branch, and never write into their worktree.
5. **Bugs in your partner's files.** Tell your partner, with the input that goes wrong and what the rules in their prompt say should happen. Never edit their files. The owner decides whether it is a bug against their prompt's rules; if it is, the owner fixes it in their own files, in one extra commit with the message `fix(<their prompt id>): <what was fixed>`, runs the check script, and tells you. If you two disagree, write both views in your logs and ask the client.
6. **Change requests.** Stop and write a change request when anything you need is outside your allowed files or rules. That covers: a file not listed for you, `run_types.py`, any given test file, a public name or signature in another package, a new dependency, settings files or tool configuration, or anything in DO NOT. Write it in your log as `## <date and time> CHANGE REQUEST: <title>`, with the file, the exact change, why it is needed, and what breaks without it. Tell your partner and the client, then work on something else, or wait. Do not make the change until the client answers in your own session. The manager checks every change request against the project rules and security policy, and the client decides.
7. **Merging your partner's work.** The only merge you may run is `git merge --no-ff feature/<partner branch>`, with the default merge message, and only after your partner tells you a commit is ready and their check script passed. You may do this again whenever your partner tells you about a new commit. If the merge stops with a conflict, run `git merge --abort`, tell your partner, and report it. Never rebase, never merge anything else, never merge into `main`.
8. **The end.** You are done when both branches contain all of both engineers' commits, `git diff feature/<partner branch> HEAD --stat` prints nothing (both branches hold the same files), and the check script shows 4 of 4 PASS and `270 passed` on both. Then each of you sends the report to the client.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\s02_pipeline_finish_runner`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s02_pipeline_finish_runner`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s02_pipeline_download_cli.md docs/prompts/s02_pipeline_finish_runner.md` prints both paths.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `237 passed`.

Then say hello to Engineer A (rule 1), and start your log (rule 2) with the result of this step.

**Step 2. Create `src/lsg_scraper/pipeline/run_types.py`** with exactly this content. Do not change it (a change is a change request, rule 6).

```python
"""Types shared by the steps of a run: the pages handed over, and the result.

The download step (``download.py``) gives a list of ``RunPage``. The check
step (``finish.py``) reads them and gives a ``RunResult``. ``runner.py`` joins
the two steps. Keeping these types in their own module lets each step be
written and tested on its own.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from lsg_scraper.output.ledger import LedgerEntry
from lsg_scraper.validation.checks import ValidationReport


class TextGetter(Protocol):
    """Anything that downloads a URL and returns its text.

    ``PoliteHttpClient`` is one. Tests use a fake that never touches the network.
    """

    def get_text(self, url: str) -> str:
        """Download ``url`` and return the body as text.

        Args:
            url: The absolute URL to download.

        Returns:
            The response body as text.
        """
        ...


@dataclass(frozen=True, slots=True)
class RunPage:
    """One page of a run, downloaded now or read back from a saved run.

    Attributes:
        number: The page's position in the run, counted from 1.
        url: The URL the page came from, or "" when re-checking a saved run.
        saved_path: The saved HTML file of this page.
        html: The page's HTML.
    """

    number: int
    url: str
    saved_path: Path
    html: str


@dataclass(frozen=True, slots=True)
class RunResult:
    """The outcome of one run.

    Attributes:
        succeeded: True if every check passed and the files were written.
        message: Plain-English summary for the user.
        csv_path: The CSV written, or None if nothing was written.
        ledger_entries: The ledger lines appended (empty on failure).
        validation: The check results, or None if the run failed before checking.
    """

    succeeded: bool
    message: str
    csv_path: Path | None
    ledger_entries: tuple[LedgerEntry, ...]
    validation: ValidationReport | None
```

**Step 3. Create `src/lsg_scraper/pipeline/finish.py`** with one public function:

```python
def check_and_write(
    config: SiteConfig,
    pages: Sequence[RunPage],
    output_directory: Path,
    run_timestamp: str,
    snapshot: ProgressSnapshot,
    reporter: ProgressReporter,
) -> RunResult:
```

`run_timestamp` is the ledger timestamp, for example `2026-12-07T14:30:00+05:30`. "Where" below means `f"{page.url} (saved as {page.saved_path})"`, or `f"saved as {page.saved_path}"` when `page.url` is `""` (a re-checked saved run). A failed result is `RunResult(False, <message>, None, (), <validation>)`. The messages are exact.

a. **Read the tables.** Set `snapshot.status_text = "Reading tables"` and report. Parse every page with `parse_table(page.html, config.table.selector)`, in order. If one raises `TableNotFoundError` or `TableShapeError`, return a failed result at once, with validation `None` and the message `f"Page {page.number} could not be read: {error} Page: {where}"`.

b. **Build the records** with `build_records(tables, config.columns)`. A `RecordBuildError` returns a failed result with validation `None` and the message `f"The records could not be built: {error}"`. Then `sort_and_renumber(records, config.output.sort_by, config.columns)`.

c. **Show the counts.** Set `snapshot.status_text = "Checking counts"`, `rows_collected` (number of records), `records` (the sorted records), `expected_total_rows`, `prefix_counts_expected` (`dict(config.validation.expected_prefix_counts)`) and `prefix_counts_found` (for each expected letter, the number of records whose `code_column` value starts with it). Report.

d. **Run the checks** with `run_checks(tables, records, config)`. If the report did not pass, return a failed result with the report as validation. The message's first line is `f"Checks failed: {names}. Nothing was written."`, where names are the failed results' names joined by `", "`, in report order. Then one more line, `f"Page {page.number}: {where}"`, for each page whose table has no rows or other headers than `config.table.expected_headers`, in page order. Lines are joined with `"\n"` (spec check 2: the user gets the page URL and its saved HTML).

e. **Save.** Set `snapshot.status_text = "Saving"` and report. The CSV path is `output_directory / config.output.csv_file_name`; the ledger path is `output_directory / config.output.ledger_file_name`.
   1. In one `try`: create `output_directory` (`mkdir(parents=True, exist_ok=True)`); read the previous CSV with `read_csv` if the CSV path exists, else use `None`; `compute_changes(previous, records, config.output, run_timestamp)`; then `write_csv_atomically(csv_path, <the column names in config.columns order>, records, config.output.encoding)`. On `CsvFormatError`, `LedgerError` or `OSError`, return a failed result with the report as validation and the message `f"Saving failed, nothing was written: {error}"`.
   2. Then, in a second `try`: `append_ledger(ledger_path, entries, config.output.ledger_key_header, config.output.encoding)`. On `LedgerError` or `OSError`, return `RunResult(False, f"The CSV was written to {csv_path}, but the ledger was not updated: {error}", csv_path, (), report)`.

f. **Success.** Return `RunResult(True, f"Saved {n} rows to {csv_path}. Ledger: {summary}.", csv_path, tuple(entries), report)`, where n is the number of records and summary is `first run` when the entries are one `initial_load` line, `no changes` when they are one `no_changes` line, and otherwise `f"{added} added, {removed} removed, {changed} changed"` (changed = every line that is neither `added` nor `removed`).

g. `check_and_write` never sets `snapshot.state` or `snapshot.result_message`; the runner does. Write the module docstring and the function docstring (Args, Returns; it raises nothing for bad data).

**Step 4. Create `tests/test_finish.py`** with exactly this content. Do not change it. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and write a change request.

```python
"""Tests for the check step: tables, checks, and writing the CSV and ledger."""

import dataclasses
from pathlib import Path

from lsg_scraper.config import SiteConfig, load_site_config
from lsg_scraper.output.csv_writer import read_csv
from lsg_scraper.pipeline.finish import check_and_write
from lsg_scraper.pipeline.progress import ProgressSnapshot
from lsg_scraper.pipeline.run_types import RunPage, RunResult

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
TIME = "2026-12-07T14:30:00+05:30"
LATER = "2026-12-08T09:00:00+05:30"
Row = tuple[str, str, str, str]
ROWS: list[Row] = [
    ("1", "Gamma Panchayat", "G000003", "gamma.example"),
    ("2", "Alpha Panchayat", "G000001", "alpha.example"),
    ("3", "Beta Panchayat", "G000002", "beta.example"),
]


def _config(total: int = 3) -> SiteConfig:
    validation = dataclasses.replace(
        CONFIG.validation, expected_total_rows=total, expected_prefix_counts=(("G", total),)
    )
    return dataclasses.replace(CONFIG, validation=validation)


def _html(rows: list[Row]) -> str:
    body = "".join(
        f'<tr><td>{s}</td><td>{n}</td><td>{c}</td><td><a href="http://{w}/">{w}</a></td></tr>'
        for s, n, c, w in rows
    )
    head = "<tr><th>Slno</th><th>Localbody Name</th><th>Localbody Code</th><th>Website</th></tr>"
    return (
        '<html><body><table class="responsive-enabled">'
        f"<thead>{head}</thead><tbody>{body}</tbody></table></body></html>"
    )


def _pages(tmp_path: Path, *page_rows: list[Row], url: bool = True) -> list[RunPage]:
    pages: list[RunPage] = []
    for number, rows in enumerate(page_rows, start=1):
        saved = tmp_path / "cache" / f"page_{number - 1:03d}.html"
        address = f"https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C{number - 1}"
        pages.append(RunPage(number, address if url else "", saved, _html(rows)))
    return pages


class Recorder:
    """Keeps the status text of every snapshot it receives."""

    def __init__(self) -> None:
        self.statuses: list[str] = []

    def report(self, snapshot: ProgressSnapshot) -> None:
        if not self.statuses or self.statuses[-1] != snapshot.status_text:
            self.statuses.append(snapshot.status_text)


def _run(
    tmp_path: Path, pages: list[RunPage], config: SiteConfig | None = None, when: str = TIME
) -> tuple[RunResult, ProgressSnapshot]:
    snapshot = ProgressSnapshot()
    result = check_and_write(
        config or _config(), pages, tmp_path / "output", when, snapshot, Recorder()
    )
    return result, snapshot


def test_first_run_writes_sorted_csv_and_initial_ledger_line(tmp_path: Path) -> None:
    snapshot = ProgressSnapshot()
    result = check_and_write(
        _config(),
        _pages(tmp_path, ROWS[:2], ROWS[2:]),
        tmp_path / "output",
        TIME,
        snapshot,
        Recorder(),
    )
    csv_path = tmp_path / "output" / "localbody_codes_and_names.csv"
    assert result.succeeded
    assert result.csv_path == csv_path
    assert result.message == f"Saved 3 rows to {csv_path}. Ledger: first run."
    assert result.validation is not None and result.validation.passed
    assert read_csv(csv_path, "utf-8-sig") == [
        {
            "Slno": "1",
            "Localbody Name": "Alpha Panchayat",
            "Localbody Code": "G000001",
            "Website": "https://alpha.example/",
        },
        {
            "Slno": "2",
            "Localbody Name": "Beta Panchayat",
            "Localbody Code": "G000002",
            "Website": "https://beta.example/",
        },
        {
            "Slno": "3",
            "Localbody Name": "Gamma Panchayat",
            "Localbody Code": "G000003",
            "Website": "https://gamma.example/",
        },
    ]
    ledger = read_csv(tmp_path / "output" / "localbody_codes_and_names_ledger.csv", "utf-8-sig")
    assert ledger == [
        {
            "run_timestamp": TIME,
            "change_type": "initial_load",
            "localbody_code": "",
            "field": "",
            "old_value": "",
            "new_value": "3",
        },
    ]
    assert [entry.change_type for entry in result.ledger_entries] == ["initial_load"]
    assert snapshot.rows_collected == 3
    assert [record["Localbody Code"] for record in snapshot.records] == [
        "G000001",
        "G000002",
        "G000003",
    ]
    assert snapshot.expected_total_rows == 3
    assert snapshot.prefix_counts_expected == {"G": 3}
    assert snapshot.prefix_counts_found == {"G": 3}


def test_progress_texts_in_order(tmp_path: Path) -> None:
    recorder = Recorder()
    check_and_write(
        _config(), _pages(tmp_path, ROWS), tmp_path / "output", TIME, ProgressSnapshot(), recorder
    )
    assert recorder.statuses == ["Reading tables", "Checking counts", "Saving"]


def test_second_run_with_same_data_records_no_changes(tmp_path: Path) -> None:
    _run(tmp_path, _pages(tmp_path, ROWS))
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS), when=LATER)
    assert result.succeeded
    assert result.message.endswith("Ledger: no changes.")
    ledger = read_csv(tmp_path / "output" / "localbody_codes_and_names_ledger.csv", "utf-8-sig")
    assert [line["change_type"] for line in ledger] == ["initial_load", "no_changes"]
    assert ledger[1]["run_timestamp"] == LATER


def test_ledger_summary_counts_added_removed_and_changed(tmp_path: Path) -> None:
    _run(tmp_path, _pages(tmp_path, ROWS))
    new_rows: list[Row] = [
        ("1", "Alpha Grama Panchayat", "G000001", "alpha.example"),
        ("2", "Beta Panchayat", "G000002", "beta.example"),
        ("3", "Delta Panchayat", "G000004", "delta.example"),
    ]
    result, _ = _run(tmp_path, _pages(tmp_path, new_rows), when=LATER)
    assert result.message.endswith("Ledger: 1 added, 1 removed, 1 changed.")


def test_failed_check_writes_nothing(tmp_path: Path) -> None:
    result, snapshot = _run(tmp_path, _pages(tmp_path, ROWS), config=_config(total=4))
    assert not result.succeeded
    assert result.message == "Checks failed: Total rows, Count G. Nothing was written."
    assert result.csv_path is None
    assert result.ledger_entries == ()
    assert result.validation is not None
    assert not (tmp_path / "output").exists()
    assert snapshot.rows_collected == 3
    assert snapshot.prefix_counts_found == {"G": 3}


def test_empty_page_is_named_with_its_url_and_saved_file(tmp_path: Path) -> None:
    pages = _pages(tmp_path, ROWS, [])
    result, _ = _run(tmp_path, pages)
    lines = result.message.splitlines()
    assert lines[0] == "Checks failed: Pages with rows. Nothing was written."
    assert lines[1:] == [f"Page 2: {pages[1].url} (saved as {pages[1].saved_path})"]


def test_saved_run_pages_without_url_name_the_file_only(tmp_path: Path) -> None:
    pages = _pages(tmp_path, ROWS, [], url=False)
    result, _ = _run(tmp_path, pages)
    assert result.message.splitlines()[1:] == [f"Page 2: saved as {pages[1].saved_path}"]


def test_page_without_the_table_fails_before_checking(tmp_path: Path) -> None:
    pages = _pages(tmp_path, ROWS)
    broken = dataclasses.replace(pages[0], html="<html><body>No table</body></html>")
    result, _ = _run(tmp_path, [broken])
    assert not result.succeeded
    assert result.message.startswith("Page 1 could not be read:")
    assert str(broken.saved_path) in result.message
    assert result.validation is None
    assert not (tmp_path / "output").exists()


def test_previous_csv_in_wrong_shape_writes_nothing(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    csv_path = output / "localbody_codes_and_names.csv"
    csv_path.write_bytes(b"a,b\r\n1\r\n")
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
    assert not result.succeeded
    assert result.message.startswith("Saving failed, nothing was written:")
    assert csv_path.read_bytes() == b"a,b\r\n1\r\n"
    assert not (output / "localbody_codes_and_names_ledger.csv").exists()


def test_ledger_that_cannot_be_appended_is_reported(tmp_path: Path) -> None:
    output = tmp_path / "output"
    output.mkdir()
    ledger_path = output / "localbody_codes_and_names_ledger.csv"
    ledger_path.write_bytes(b"other,header\r\n")
    result, _ = _run(tmp_path, _pages(tmp_path, ROWS))
    csv_path = output / "localbody_codes_and_names.csv"
    assert not result.succeeded
    assert result.message.startswith(
        f"The CSV was written to {csv_path}, but the ledger was not updated:"
    )
    assert result.csv_path == csv_path
    assert ledger_path.read_bytes() == b"other,header\r\n"
```

**Step 5. Commit Part 1.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `247 passed`.
- Commit exactly as in Step 10, with the Part 1 message from COMMIT.
- Tell Engineer A: "Part 1 committed as <hash>, check script 247 passed." Log it.

**Step 6. First merge.** When Engineer A tells you their Part 1 is committed and passed, merge it (rule 7). Then `uv run python scripts/check.py` must show 4 of 4 PASS and `258 passed`. Tell Engineer A the result. While you wait, read Engineer A's `download.py` as it appears on their branch, against the rules in their prompt, and tell them what you find (rule 5).

**Step 7. Change `src/lsg_scraper/pipeline/runner.py`.** Keep the three public functions and their positional parameters.

a. Remove the `RunResult` class from `runner.py` and import it from `run_types.py` instead. Add `__all__ = ["RunResult", "list_site_ids", "recheck_saved_run", "run_site"]`, so `from lsg_scraper.pipeline.runner import RunResult` keeps working (mypy strict needs `__all__` to accept that).

b. `list_site_ids(sites_dir)`: the names without `.toml` of the files matching `*.toml` directly in `sites_dir`, sorted.

c. `run_site(site_id, sites_dir, project_root, reporter, *, client: TextGetter | None = None, now: Callable[[], datetime] = <a private function returning datetime.now(tz=UTC)>)`. The two keyword-only parameters exist for tests; the web UI and the command line leave them out.
   1. `snapshot = ProgressSnapshot(state=RunState.RUNNING, status_text="Loading settings")`; report.
   2. In one `try`: `config = load_site_config(find_site_config(site_id, sites_dir))`; `moment = now().astimezone(<the time zone of config.output.timestamp_utc_offset>)` (a small private helper turns `+05:30` into a `datetime.timezone`; the settings loader already checks its form); `cache = PageCache(project_root / "cache", config.site.id, moment.strftime("%Y-%m-%dT%H-%M-%S"))`; the client is `client`, or `PoliteHttpClient(config.fetch)` when it is `None`; `pages = download_pages(config, <client>, cache, snapshot, reporter)`. On `ConfigError`, `FetchError`, `OSError` or `ValueError`, the result is `RunResult(False, f"The run stopped: {error}", None, (), None)`.
   3. Otherwise the result is `check_and_write(config, pages, project_root / config.output.directory, moment.isoformat(timespec="seconds"), snapshot, reporter)`.
   4. **Finish** (one private helper, used by both functions): `snapshot.state` = `RunState.SUCCEEDED` or `RunState.FAILED`; `snapshot.status_text` = `"Saved"`, or `f"Failed: {<first line of the message>}"`; `snapshot.result_message` = the message; report; return the result. `run_site` never raises for a failed run.

d. `recheck_saved_run(site_id, sites_dir, project_root, run_directory, reporter, *, now: Callable[[], datetime] = <the same function>)`:
   1. Start as in c1.
   2. In one `try`: load the config and `moment` as in c2, and `saved = load_saved_run(run_directory)`. On `ConfigError`, `OSError` or `ValueError`, the result is `RunResult(False, f"The re-check stopped: {error}", None, (), None)`.
   3. Turn each `(index, html)` into `RunPage(index + 1, "", run_directory / f"page_{index:03d}.html", html)`. Set `snapshot.pages_done` and `snapshot.pages_total` to the number of pages.
   4. The result is `check_and_write(...)` exactly as in c3 (a re-check writes the CSV and ledger like a run, spec C-02). Finish as in c4.

e. Update the module docstring and every docstring (remove the `NotImplementedError` Raises lines).

**Step 8. Create `tests/test_runner.py`** with exactly this content. Do not change it.

```python
"""Tests for running a whole site, and re-checking a saved run, end to end."""

import shutil
from datetime import UTC, datetime
from pathlib import Path

from lsg_scraper.fetching.errors import FetchError
from lsg_scraper.output.csv_writer import read_csv
from lsg_scraper.pipeline.progress import ProgressSnapshot, RunState
from lsg_scraper.pipeline.runner import list_site_ids, recheck_saved_run, run_site

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REAL_SETTINGS = PROJECT_ROOT / "sites" / "lsgkerala_websites.toml"
SITE = "lsgkerala_websites"
ROBOTS_URL = "https://lsgkerala.gov.in/robots.txt"
PAGE_URL = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C{}"
RUN_FOLDER = "2026-12-07T14-30-00"
LEDGER_TIME = "2026-12-07T14:30:00+05:30"


def _nine_am_utc() -> datetime:
    # 09:00 UTC is 14:30 in India (UTC+05:30).
    return datetime(2026, 12, 7, 9, 0, 0, tzinfo=UTC)


def _sites_dir(tmp_path: Path) -> Path:
    """Copy the real settings, but expect the 3 rows of the fake pages."""
    text = REAL_SETTINGS.read_text(encoding="utf-8")
    text = text.replace("expected_total_rows = 1200", "expected_total_rows = 3")
    counts = "B = 152\nC = 6\nD = 14\nG = 941\nM = 87\n"
    assert counts in text
    text = text.replace(counts, "G = 3\n")
    sites = tmp_path / "sites"
    sites.mkdir()
    (sites / f"{SITE}.toml").write_text(text, encoding="utf-8")
    return sites


def _table(rows: list[tuple[str, str, str]]) -> str:
    body = "".join(
        f'<tr><td>{s}</td><td>{n}</td><td>{c}</td><td><a href="http://x/">{c.lower()}.example</a>'
        "</td></tr>"
        for s, n, c in rows
    )
    head = "<tr><th>Slno</th><th>Localbody Name</th><th>Localbody Code</th><th>Website</th></tr>"
    return f'<table class="responsive-enabled"><thead>{head}</thead><tbody>{body}</tbody></table>'


def _pages() -> dict[str, str]:
    next_1 = '<li class="pager__item--next"><a href="?page=%2C%2C%2C1">Next</a></li>'
    return {
        ROBOTS_URL: "User-agent: *\nDisallow: /user/login\n",
        PAGE_URL.format(0): _table([("1", "Gamma", "G000003"), ("2", "Alpha", "G000001")])
        + f"<ul>{next_1}</ul>",
        PAGE_URL.format(1): _table([("3", "Beta", "G000002")]),
    }


class FakeWeb:
    """Serves fixed texts by URL; anything else is an HTTP 404."""

    def __init__(self, texts: dict[str, str]) -> None:
        self.texts = texts

    def get_text(self, url: str) -> str:
        if url not in self.texts:
            raise FetchError(f"{url} answered with HTTP status 404, which is not retried.")
        return self.texts[url]


class Recorder:
    """Keeps the last snapshot and every status text."""

    def __init__(self) -> None:
        self.last: ProgressSnapshot | None = None
        self.statuses: list[str] = []

    def report(self, snapshot: ProgressSnapshot) -> None:
        self.last = snapshot
        if not self.statuses or self.statuses[-1] != snapshot.status_text:
            self.statuses.append(snapshot.status_text)


def test_list_site_ids(tmp_path: Path) -> None:
    (tmp_path / "b_site.toml").write_text("", encoding="utf-8")
    (tmp_path / "a_site.toml").write_text("", encoding="utf-8")
    (tmp_path / "README.md").write_text("", encoding="utf-8")
    assert list_site_ids(tmp_path) == ["a_site", "b_site"]
    assert list_site_ids(PROJECT_ROOT / "sites") == [SITE]


def test_run_site_downloads_checks_and_saves(tmp_path: Path) -> None:
    recorder = Recorder()
    result = run_site(
        SITE, _sites_dir(tmp_path), tmp_path, recorder, client=FakeWeb(_pages()), now=_nine_am_utc
    )
    csv_path = tmp_path / "output" / "localbody_codes_and_names.csv"
    assert result.succeeded, result.message
    assert result.csv_path == csv_path
    rows = read_csv(csv_path, "utf-8-sig")
    assert [row["Localbody Code"] for row in rows] == ["G000001", "G000002", "G000003"]
    ledger = read_csv(tmp_path / "output" / "localbody_codes_and_names_ledger.csv", "utf-8-sig")
    assert [(line["run_timestamp"], line["change_type"]) for line in ledger] == [
        (LEDGER_TIME, "initial_load")
    ]
    saved = tmp_path / "cache" / SITE / RUN_FOLDER
    assert sorted(path.name for path in saved.iterdir()) == ["page_000.html", "page_001.html"]
    assert recorder.last is not None
    assert recorder.last.state is RunState.SUCCEEDED
    assert recorder.last.result_message == result.message
    assert recorder.statuses[0] == "Loading settings"
    assert recorder.statuses[-1] == "Saved"


def test_run_site_that_cannot_download_fails_and_writes_nothing(tmp_path: Path) -> None:
    pages = _pages()
    del pages[ROBOTS_URL]
    recorder = Recorder()
    result = run_site(
        SITE, _sites_dir(tmp_path), tmp_path, recorder, client=FakeWeb(pages), now=_nine_am_utc
    )
    assert not result.succeeded
    assert result.message.startswith("The run stopped:")
    assert "robots.txt" in result.message
    assert result.validation is None
    assert not (tmp_path / "output").exists()
    assert recorder.last is not None
    assert recorder.last.state is RunState.FAILED
    assert recorder.statuses[-1] == f"Failed: {result.message}"


def test_run_site_with_unknown_site_fails_without_an_exception(tmp_path: Path) -> None:
    result = run_site(
        "no_such_site", _sites_dir(tmp_path), tmp_path, Recorder(), client=FakeWeb({})
    )
    assert not result.succeeded
    assert result.message.startswith("The run stopped:")


def test_failed_check_is_a_failed_run(tmp_path: Path) -> None:
    pages = _pages()
    # Serial number 5 instead of 3: a skipped or doubled page would look like this.
    pages[PAGE_URL.format(1)] = _table([("5", "Beta", "G000002")])
    result = run_site(
        SITE, _sites_dir(tmp_path), tmp_path, Recorder(), client=FakeWeb(pages), now=_nine_am_utc
    )
    assert not result.succeeded
    assert result.message == "Checks failed: Serial numbers. Nothing was written."
    assert result.validation is not None
    assert not (tmp_path / "output").exists()


def test_two_runs_in_the_same_second_do_not_mix(tmp_path: Path) -> None:
    sites = _sites_dir(tmp_path)
    first = run_site(SITE, sites, tmp_path, Recorder(), client=FakeWeb(_pages()), now=_nine_am_utc)
    second = run_site(SITE, sites, tmp_path, Recorder(), client=FakeWeb(_pages()), now=_nine_am_utc)
    assert first.succeeded
    assert not second.succeeded
    assert second.message.startswith("The run stopped:")


def test_recheck_saved_run_without_downloading(tmp_path: Path) -> None:
    sites = _sites_dir(tmp_path)
    run_site(SITE, sites, tmp_path, Recorder(), client=FakeWeb(_pages()), now=_nine_am_utc)
    shutil.rmtree(tmp_path / "output")
    recorder = Recorder()
    result = recheck_saved_run(
        SITE, sites, tmp_path, tmp_path / "cache" / SITE / RUN_FOLDER, recorder, now=_nine_am_utc
    )
    assert result.succeeded, result.message
    rows = read_csv(tmp_path / "output" / "localbody_codes_and_names.csv", "utf-8-sig")
    assert len(rows) == 3
    assert recorder.last is not None
    assert recorder.last.pages_done == 2
    assert recorder.last.pages_total == 2
    assert recorder.last.state is RunState.SUCCEEDED


def test_recheck_of_a_missing_folder_fails_without_an_exception(tmp_path: Path) -> None:
    result = recheck_saved_run(
        SITE, _sites_dir(tmp_path), tmp_path, tmp_path / "nothing", Recorder()
    )
    assert not result.succeeded
    assert result.message.startswith("The re-check stopped:")
```

Then **replace the whole content of `src/lsg_scraper/pipeline/README.md`** with exactly this:

```markdown
# pipeline

Owners: Engineer A (`download.py`) and Engineer B (`finish.py`, `runner.py`), built together in Sprint 2 (drift D-003). `run_types.py` is shared.
Sprint: 2
Job: Runs everything in order and reports progress; command line.
May import: any `lsg_scraper` module except `lsg_scraper.web` and `lsg_scraper.cli`. Only `pipeline`, `web` and `cli` may import it.

## Files

- `progress.py`: `RunState`, `ProgressSnapshot` and the `ProgressReporter` protocol.
- `run_types.py`: `TextGetter`, `RunPage` and `RunResult`, the types the steps hand to each other.
- `download.py`: `download_pages`. Reads robots.txt (a failure stops the run), then follows the Next links (or the fallback page range) and saves every page as it arrives.
- `finish.py`: `check_and_write`. Reads every table, runs every check, and writes the CSV and the ledger only if all checks pass.
- `runner.py`: `list_site_ids`, `run_site` and `recheck_saved_run`. Joins the two steps, makes the run timestamps, and turns every error into a failed `RunResult`.
```

**Step 9. Commit Part 2, then the second merge.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `266 passed`. Commit exactly as in Step 10, with the Part 2 message. Tell Engineer A.
- When Engineer A tells you their Part 2 is committed and passed, merge it (rule 7). The check script must then show 4 of 4 PASS and `270 passed`.
- Read Engineer A's `cli.py` changes against their prompt, and tell them what you find (rule 5). If either of you makes a fix commit, merge the other's branch again afterwards. Finish when rule 8 is met.

**Step 10. How to commit (every commit).**
- Check LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you own, `git add -A` and run it again until clean. If a hook wants to change any file you do not own, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell** (M-004), in the terminal so the hooks run: `git commit -F - <<'EOF'`, then the exact message lines, then `EOF`.

DO NOT:
- Do not change any file other than `src/lsg_scraper/pipeline/run_types.py` (created once, as given), `src/lsg_scraper/pipeline/finish.py`, `tests/test_finish.py`, `src/lsg_scraper/pipeline/runner.py`, `tests/test_runner.py` and `src/lsg_scraper/pipeline/README.md`. Engineer A's files reach your branch only through rule 7 merges.
- Do not touch `fetching`, `output`, `parsing`, `processing`, `validation` or any other package, `progress.py`, `download.py`, `cli.py` or any `web` file. If one needs a change, that is a change request (rule 6). This includes the `CheckResult.detail` docstring example noted in your wave 3 report: leave it for now.
- Do not add your own extra tests; the test counts above must hold. A bug that needs a new test is a change request.
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- No `assert` in `src/`. Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`.
- Do not use `--no-verify`. Do not push, add a remote, rebase, amend, delete branches, or create any other branch or worktree. The only merges allowed are those in rule 7. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in` or any live website, and do not run `lsg-scraper run` (it would download for real). The first live run is the client's.
- Do not write the client's email into any file, log or report. Do not add a `Co-Authored-By` line to any commit.
- Do not make decisions of your own outside the rules. If anything is unclear, agree it with Engineer A only if both your prompts already allow it; otherwise it is a question for the client.

VERIFY (run each at the end and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `270 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly 10 files: `src/lsg_scraper/cli.py`, `src/lsg_scraper/pipeline/README.md`, `src/lsg_scraper/pipeline/download.py`, `src/lsg_scraper/pipeline/finish.py`, `src/lsg_scraper/pipeline/run_types.py`, `src/lsg_scraper/pipeline/runner.py`, `tests/test_cli.py`, `tests/test_download.py`, `tests/test_finish.py`, `tests/test_runner.py`.
4. `git diff feature/s02_pipeline_download_cli HEAD --stat`: prints nothing.
5. `git hash-object src/lsg_scraper/pipeline/run_types.py tests/test_download.py tests/test_cli.py tests/test_finish.py tests/test_runner.py src/lsg_scraper/pipeline/README.md`: prints, in this order, `07dd732ffced9a414f02e89e5d3d6c905f888853`, `4a3a2ec0f5b2442decadd67be144fc36ddaad64f`, `283a1449dbdd527c9040dad223f8ae47ea15f66c`, `11a33bfef9d335815c14bc6dea2700c0dc99b73d`, `a87557394589c57c8ac58373600985efb5a5c7cd`, `29bd924c0f2d4e4db61197d49ffa610def2fa77b`.
6. For each of your own commits: `git show --stat --format=%s <hash>` lists only files you own. Paste each.
7. `git log --format='%h %s' main..HEAD`: your commits and Engineer A's, plus the merge commits. For each of your own commits, `git log -1 --format=%B <hash> | head -c 5` (in Git Bash) prints `feat(` (or `fix(s` for a fix commit).
8. `git ls-files --eol` for your six files: all show `i/lf`. `git status --short`: empty.

COMMIT (exact messages; a fix commit, if any, uses the form in rule 5):

Part 1:

```text
feat(s02_pipeline_finish_runner): read, check and save the pages of a run

Every page's table is read, every check runs, and the CSV and ledger are
written only when all pass. A failure names the page URL and saved file.
```

Part 2:

```text
feat(s02_pipeline_finish_runner): join the download and check steps

run_site and recheck_saved_run load the settings, make the timestamps,
run both steps and turn every error into a failed result with progress.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files, and which files.
5. Commit hashes (yours, Engineer A's, the merges) and branch.
6. Pairing summary: what you and Engineer A agreed, bugs found in each other's code and how they were settled, and whether direct messaging worked or the log was used. Paste your whole log file.
7. Change requests (each, with the client's answer if any).
8. Questions (anything unclear; nothing decided on your own).
9. Noticed but not touched.
