# Prompt s01_fetching_http_client: the polite HTTP client

| Field | Value |
| --- | --- |
| Prompt ID | `s01_fetching_http_client` |
| Sprint | 1, wave 1 (runs in parallel with `s01_parsing_table`) |
| Engineer | Engineer A |
| Branch | `feature/s01_fetching_http_client`, from `main`, in its own worktree |
| Status | Ready (after the client accepts O-13 to O-15) |
| Written by | Manager, 2026-12-07 |
| Spec | `docs/REQUIREMENTS.md` v1.0, section 6; client decisions O-13 to O-15 in `RESUME_HERE.md` |

## Before you run this (client only)

1. Make sure the manager's commit that adds this prompt is on `main`, and that the main folder is clean (`git status --short` prints nothing).
2. Create this engineer's own working folder. It is a git worktree: a second copy of the project, on its own branch, that shares the same history. It lives next to the project folder, not inside it, so the two engineers working at the same time never touch each other's files, and the main folder stays on `main` for you and the manager. Run in PowerShell:

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s01_fetching_http_client D:\Study\open_source\scrapper_worktrees\s01_fetching_http_client main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s01_fetching_http_client` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

On a throw-away copy of `main` (`6ca3e03`) in the manager's temporary folder, outside the repository: baseline 4 of 4 PASS, 109 passed. The test file below, with a trial implementation that follows the rules in Step 3, gave 25 passed, ruff check and ruff format clean, mypy strict clean. Two traps found and avoided in the given test code: a seeded `random.Random(...)` in tests trips ruff S311 (replaced by `FixedRandom`), and ruff RUF036 wants `None` last in the adapter's type unions. A fake adapter does not run requests' own charset guess, so the rule in Step 3e reads the charset from the header itself. With `s01_parsing_table` also applied, the full suite gave 147 passed. The copy was not committed anywhere.

---

TASK: Implement `PoliteHttpClient.get_text` in `src/lsg_scraper/fetching/http_client.py`, with the given test file and a short README update, exactly as described below, and nothing else.

BACKGROUND:
- Read `docs/REQUIREMENTS.md` section 6 (downloading and politeness), then `src/lsg_scraper/fetching/http_client.py`, `src/lsg_scraper/fetching/errors.py`, `src/lsg_scraper/config/models.py` (`FetchSettings`) and `sites/lsgkerala_websites.toml` (`[fetch]`).
- This is the only code that will talk to the live site. The client's rule is "do not write wrong data and it is a must", so every failure must be loud and clear, never silent.
- Another engineer is working at the same time in a different worktree on `parsing`. Do not touch any file outside the list in DO NOT.
- The client is learning Python and will read this code. Use clear names, type hints, Google-style docstrings, and a short comment wherever the reason is not obvious, as in `src/lsg_scraper/config/loader.py`. Small private helper functions or methods are welcome.
- No network access, ever. Do not open, fetch or test against `lsgkerala.gov.in` or any other live site. The tests use a fake adapter, and `tests/conftest.py` blocks sockets.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in the worktree folder `D:\Study\open_source\scrapper_worktrees\s01_fetching_http_client`. Run `uv sync` first (this folder needs its own `.venv`). Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s01_fetching_http_client`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s01_fetching_http_client.md` prints that path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `109 passed`.

**Step 2. Do not create a branch.** The client already created `feature/s01_fetching_http_client` with the worktree. Stay on it.

**Step 3. Change `src/lsg_scraper/fetching/http_client.py`.** Keep the class name, the method name and the existing constructor parameters. Follow these rules exactly; the tests in Step 4 check each one.

a. **New constructor parameter.** Add `clock: Callable[[], float] = time.monotonic` as the last parameter of `__init__`, store it as `self._clock`, and add to the Args section: `clock: Function that returns the current time in seconds. Tests pass a fake.` Use `self._clock()` wherever the code needs the time.

b. **Waiting between requests.** Before every attempt (the first attempt of a call and every retry), if a previous attempt exists (`self._last_request_monotonic` is not None):
   - `required = delay_seconds + self._random.uniform(0, jitter_seconds)` (call `uniform` with exactly these two arguments, once per attempt),
   - `elapsed = self._clock() - self._last_request_monotonic`,
   - if `elapsed < required`, call `self._sleep(required - elapsed)`; otherwise do not call `self._sleep`.
   If there was no previous attempt, do not wait and do not call `uniform`.
   After every attempt, whatever its outcome (answer, error or exception), set `self._last_request_monotonic = self._clock()`.

c. **The request.** `self._session.get(url, headers={"User-Agent": user_agent}, timeout=timeout_seconds, verify=True)`. Always pass `verify=True` explicitly, so certificate checks stay on even if the session was set up with `verify=False`.

d. **Outcomes of one attempt.** Catch `requests.exceptions.SSLError` before `requests.ConnectionError`, because it is a kind of `ConnectionError`.
   - `requests.exceptions.SSLError`: final. Raise `FetchError` with a message that contains the URL and the word `certificate`, and says that certificate checks stay on. Never retry it and never switch verification off.
   - `requests.ConnectionError` or `requests.Timeout`: may be retried (rule e).
   - Any other `requests.RequestException`: final. Raise `FetchError` with the URL and the reason.
   - Status 200 to 299: success. Decode the body (rule f) and return it.
   - Status in `retry_status_codes`: may be retried (rule e).
   - Any other status: final. Raise `FetchError` with the URL and the status code.
   Use `raise ... from error` when raising from a caught exception.

e. **Retries.** At most `max_retries` retries after the first attempt (so at most `max_retries + 1` attempts). Before retry number `n` (1, 2, 3), call `self._sleep(wait)` where `wait = retry_backoff_seconds[n - 1]`. If that failed attempt was an answer with a `Retry-After` header whose value, after `.strip()`, is only the digits 0 to 9 (check with `re.fullmatch(r"[0-9]+", value)`), then `wait = max(retry_backoff_seconds[n - 1], min(float(value), retry_after_cap_seconds))`. Any other `Retry-After` value (an HTTP date, text) is ignored, and the backoff value is used (O-13). After the rule-b wait check, the retry attempt follows. When all attempts fail, raise `FetchError` with the URL, the number of attempts and the last reason.

f. **Decoding.** Do not use `response.text`, because for `text/html` without a charset `requests` guesses ISO-8859-1. Instead:
   - read the charset from the `Content-Type` header with the standard library: `message = email.message.Message()`, `message["content-type"] = response.headers.get("Content-Type", "")`, `charset = message.get_content_charset()`;
   - if there is no charset, use `"utf-8"` (O-15);
   - return `response.content.decode(charset)` (strict, no `errors=` argument). If that raises `UnicodeDecodeError` or `LookupError`, raise `FetchError` with the URL and the reason. This is final, not retried.

g. Update the `get_text` docstring so it describes these rules in a few plain lines (replace the "Sprint 1 must:" list), and keep its Args, Returns and Raises sections accurate. Remove the `raise NotImplementedError`.

**Step 4. Create `tests/test_http_client.py`** with exactly this content (the manager ran it against a trial implementation; see "Manager pre-flight" in the prompt file). Do not change it. If a test fails, fix your implementation, not the test. If you believe a test is wrong, stop and report.

```python
"""Tests for the polite HTTP client. No test touches the network."""

import random
from collections.abc import Mapping
from pathlib import Path

import pytest
import requests
from requests.adapters import BaseAdapter
from requests.models import PreparedRequest, Response

from lsg_scraper.config import FetchSettings, load_site_config
from lsg_scraper.fetching.errors import FetchError
from lsg_scraper.fetching.http_client import PoliteHttpClient

REAL_SETTINGS = Path(__file__).resolve().parents[1] / "sites" / "lsgkerala_websites.toml"
URL = "https://example.org/list?page=1"


class FakeAdapter(BaseAdapter):
    """Answers requests from a list instead of the network, and records each request."""

    def __init__(self, answers: list[Response | Exception]) -> None:
        super().__init__()
        self.answers = answers
        self.sent: list[tuple[PreparedRequest, object, object]] = []

    def send(
        self,
        request: PreparedRequest,
        stream: bool = False,
        timeout: float | tuple[float, float] | tuple[float, None] | None = None,
        verify: bool | str = True,
        cert: bytes | str | tuple[bytes | str, bytes | str] | None = None,
        proxies: Mapping[str, str] | None = None,
    ) -> Response:
        self.sent.append((request, timeout, verify))
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        answer.request = request
        answer.url = request.url or ""
        return answer

    def close(self) -> None:
        pass


def _response(status: int, body: bytes, headers: dict[str, str] | None = None) -> Response:
    """Build a response as the server would send it."""
    response = Response()
    response.status_code = status
    response._content = body
    response.headers.update(headers or {})
    return response


class FakeClock:
    """A clock that only moves when the client sleeps or the test moves it."""

    def __init__(self) -> None:
        self.now = 1000.0
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class FixedRandom(random.Random):
    """A random source that always picks one quarter of the way along the range."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list[tuple[float, float]] = []

    def uniform(self, a: float, b: float) -> float:
        self.calls.append((a, b))
        return a + (b - a) * 0.25


def _settings() -> FetchSettings:
    return load_site_config(REAL_SETTINGS).fetch


def _client(
    answers: list[Response | Exception], clock: FakeClock, session: requests.Session | None = None
) -> tuple[PoliteHttpClient, FakeAdapter, FixedRandom]:
    session = session if session is not None else requests.Session()
    adapter = FakeAdapter(answers)
    session.mount("https://", adapter)
    jitter = FixedRandom()
    client = PoliteHttpClient(
        _settings(), session=session, sleep=clock.sleep, random_source=jitter, clock=clock.monotonic
    )
    return client, adapter, jitter


def _ok(text: str = "<html>ok</html>") -> Response:
    return _response(200, text.encode("utf-8"), {"Content-Type": "text/html; charset=utf-8"})


def test_returns_text_and_sends_polite_request() -> None:
    clock = FakeClock()
    client, adapter, _ = _client([_ok("hello")], clock)
    assert client.get_text(URL) == "hello"
    request, timeout, verify = adapter.sent[0]
    assert request.url == URL
    assert request.headers["User-Agent"] == "lsg-scraper/0.1"
    assert timeout == 30.0
    assert verify is not False


def test_first_request_does_not_wait() -> None:
    clock = FakeClock()
    client, _, _ = _client([_ok()], clock)
    client.get_text(URL)
    assert clock.sleeps == []


def test_second_request_waits_delay_plus_jitter() -> None:
    clock = FakeClock()
    client, _, jitter = _client([_ok(), _ok()], clock)
    client.get_text(URL)
    client.get_text(URL)
    # 5.0 seconds delay plus a quarter of the 2.0 seconds jitter range.
    assert clock.sleeps == [pytest.approx(5.5)]
    assert jitter.calls == [(0, 2.0)]


def test_no_wait_when_enough_time_has_passed() -> None:
    clock = FakeClock()
    client, _, _ = _client([_ok(), _ok()], clock)
    client.get_text(URL)
    clock.now += 60.0
    client.get_text(URL)
    assert clock.sleeps == []


@pytest.mark.parametrize("status", [429, 500, 502, 503, 504])
def test_retries_status_then_succeeds(status: int) -> None:
    clock = FakeClock()
    client, adapter, _ = _client([_response(status, b""), _ok("done")], clock)
    assert client.get_text(URL) == "done"
    assert len(adapter.sent) == 2
    assert clock.sleeps == [10.0]


@pytest.mark.parametrize(
    "error",
    [requests.ConnectionError("refused"), requests.Timeout("slow")],
    ids=["conn", "timeout"],
)
def test_retries_connection_error_and_timeout(error: Exception) -> None:
    clock = FakeClock()
    client, adapter, _ = _client([error, _ok("done")], clock)
    assert client.get_text(URL) == "done"
    assert len(adapter.sent) == 2
    assert clock.sleeps == [10.0]


def test_gives_up_after_max_retries() -> None:
    clock = FakeClock()
    client, adapter, _ = _client([_response(503, b"") for _ in range(4)], clock)
    with pytest.raises(FetchError) as caught:
        client.get_text(URL)
    assert URL in str(caught.value)
    assert len(adapter.sent) == 4
    assert clock.sleeps == [10.0, 20.0, 40.0]


@pytest.mark.parametrize(
    ("header", "expected_wait"),
    [
        ("30", 30.0),
        ("500", 120.0),
        ("5", 10.0),
        ("Wed, 21 Oct 2026 07:28:00 GMT", 10.0),
        ("soon", 10.0),
    ],
    ids=["30", "capped", "below-backoff", "http-date", "not-a-number"],
)
def test_retry_after_is_obeyed(header: str, expected_wait: float) -> None:
    clock = FakeClock()
    client, _, _ = _client([_response(429, b"", {"Retry-After": header}), _ok()], clock)
    client.get_text(URL)
    assert clock.sleeps == [expected_wait]


@pytest.mark.parametrize("status", [403, 404])
def test_other_status_is_final(status: int) -> None:
    clock = FakeClock()
    client, adapter, _ = _client([_response(status, b""), _ok()], clock)
    with pytest.raises(FetchError) as caught:
        client.get_text(URL)
    assert str(status) in str(caught.value)
    assert len(adapter.sent) == 1
    assert clock.sleeps == []


def test_tls_error_is_final() -> None:
    clock = FakeClock()
    client, adapter, _ = _client([requests.exceptions.SSLError("bad cert"), _ok()], clock)
    with pytest.raises(FetchError) as caught:
        client.get_text(URL)
    assert "certificate" in str(caught.value)
    assert len(adapter.sent) == 1


def test_other_request_error_is_final() -> None:
    clock = FakeClock()
    client, adapter, _ = _client([requests.TooManyRedirects("loop"), _ok()], clock)
    with pytest.raises(FetchError):
        client.get_text(URL)
    assert len(adapter.sent) == 1


def test_text_without_charset_is_read_as_utf8() -> None:
    clock = FakeClock()
    body = "മലയാളം".encode()
    client, _, _ = _client([_response(200, body, {"Content-Type": "text/html"})], clock)
    assert client.get_text(URL) == "മലയാളം"


def test_charset_from_header_is_used() -> None:
    clock = FakeClock()
    body = "café".encode("latin-1")
    headers = {"Content-Type": "text/html; charset=iso-8859-1"}
    client, _, _ = _client([_response(200, body, headers)], clock)
    assert client.get_text(URL) == "café"


def test_undecodable_body_is_final() -> None:
    clock = FakeClock()
    client, adapter, _ = _client(
        [_response(200, b"\xff\xfe\xfa", {"Content-Type": "text/html"})], clock
    )
    with pytest.raises(FetchError):
        client.get_text(URL)
    assert len(adapter.sent) == 1


def test_tls_verification_cannot_be_switched_off() -> None:
    clock = FakeClock()
    session = requests.Session()
    session.verify = False
    client, adapter, _ = _client([_ok()], clock, session=session)
    client.get_text(URL)
    _, _, verify = adapter.sent[0]
    assert verify is not False
```

**Step 5. Change `src/lsg_scraper/fetching/README.md`.** Only this edit. At the end of the `http_client.py` bullet, add a space and then this text, exactly:

```text
TLS certificate errors and pages that cannot be decoded are final and never retried. Text is decoded with the charset in the `Content-Type` header, or UTF-8 when there is none.
```

**Step 6. Run the checks.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `134 passed`.
- Check that the three files have LF line endings (`git ls-files --eol` after staging shows `i/lf`). If your editing tool writes CRLF, convert back to LF before staging.
- `git add -A`, then `uv run pre-commit run --all-files`. If a hook only fixes whitespace in a file you changed, `git add -A` and run it again until clean. If a hook wants to change any file under `docs/`, `tests/fixtures/` or `output/`, stop and report.
- Commit in the terminal, so the hooks run, with the exact message in COMMIT.

DO NOT:
- Do not change any file other than `src/lsg_scraper/fetching/http_client.py`, `src/lsg_scraper/fetching/README.md` and the new `tests/test_http_client.py`.
- Do not touch `robots.py`, `page_discovery.py`, `page_cache.py` or `errors.py`. They come in a later prompt.
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`. If a rule cannot be met, use an equivalent form that passes and explain it under Questions.
- Never set `verify=False`, never catch and silence an exception, never use `errors="replace"` or `errors="ignore"` when decoding.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, delete branches or create any other branch or worktree.
- Do not contact `lsgkerala.gov.in` or any live website.
- Do not write the client's email into any file or into your report. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own. If anything is unclear, choose nothing, and list it under Questions.

VERIFY (run each and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `134 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main`: exactly 3 files changed: `src/lsg_scraper/fetching/README.md`, `src/lsg_scraper/fetching/http_client.py` and `tests/test_http_client.py`.
4. `uv run pytest tests/test_http_client.py -v`: 25 passed. Paste the list of test IDs.
5. `git hash-object tests/test_http_client.py`: prints `02107e80efb7696f9e38d2e502752526889a2dbb` (this proves the file is exactly the one in Step 4, with LF line endings and one newline at the end).
6. `git ls-files --eol src/lsg_scraper/fetching/http_client.py src/lsg_scraper/fetching/README.md tests/test_http_client.py`: all three show `i/lf`.
7. `git log --oneline -2`: your commit on top of `main`'s last commit.
8. `git status --short`: empty.

COMMIT (one commit, exact message):

```text
feat(s01_fetching_http_client): polite HTTP client with waits, retries and strict decoding

One request at a time, delay plus jitter between requests, retries for
connection errors, timeouts and retry status codes, Retry-After obeyed up
to the cap. TLS checks always on; TLS errors and undecodable pages are final.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file, in a few lines each.
3. VERIFY results 1 to 8, each with the pasted output.
4. Hooks that changed files during Step 6, and which files.
5. Commit hash and branch.
6. Questions (anything unclear; nothing decided on your own).
7. Noticed but not touched.
