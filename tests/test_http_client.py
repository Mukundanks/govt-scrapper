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
    assert (
        request.headers["User-Agent"]
        == "lsg-scraper/0.1 (+https://github.com/Mukundanks/govt-scrapper)"
    )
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
