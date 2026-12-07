"""A polite HTTP client: one request at a time, with waits and retries."""

import email.message
import random
import re
import time
from collections.abc import Callable

import requests

from lsg_scraper.config import FetchSettings
from lsg_scraper.fetching.errors import FetchError

# A Retry-After value that is a whole number of seconds. [0-9] is used instead
# of \d, because \d also accepts digits from other scripts (for example "٣").
_RETRY_AFTER_SECONDS_PATTERN = re.compile(r"[0-9]+")

# Used when the Content-Type header names no charset (O-15).
_DEFAULT_CHARSET = "utf-8"


class PoliteHttpClient:
    """Downloads pages one at a time, following the politeness rules (spec section 6).

    The session, the sleep function, the random source and the clock can be
    replaced in tests, so tests never wait for real and never touch the network.
    """

    def __init__(
        self,
        settings: FetchSettings,
        session: requests.Session | None = None,
        sleep: Callable[[float], None] = time.sleep,
        random_source: random.Random | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Store the settings and helpers.

        Args:
            settings: The ``[fetch]`` settings of the site.
            session: HTTP session to use. A new one is made when None.
            sleep: Function that waits a number of seconds. Tests pass a fake.
            random_source: Source of the random jitter. Tests pass a seeded one.
            clock: Function that returns the current time in seconds. Tests pass a fake.
        """
        self._settings = settings
        self._session = session if session is not None else requests.Session()
        self._sleep = sleep
        self._random = random_source if random_source is not None else random.Random()
        self._clock = clock
        # Time of the previous request (from self._clock), used to space requests out.
        self._last_request_monotonic: float | None = None

    def get_text(self, url: str) -> str:
        """Download ``url`` politely and return the response body as text.

        Before every attempt, waits until ``delay_seconds`` plus a random
        0..``jitter_seconds`` have passed since the previous attempt. Each
        attempt is one GET with the ``user_agent`` header, ``timeout_seconds``
        and TLS certificate checks always on.

        Connection errors, timeouts and ``retry_status_codes`` are retried at
        most ``max_retries`` times. Before each retry the client waits the
        ``retry_backoff_seconds`` value, or longer if the server sent a
        ``Retry-After`` number of seconds (capped at ``retry_after_cap_seconds``).
        Everything else is final: TLS errors, other request errors, other
        status codes and bodies that cannot be decoded.

        The body is decoded with the charset in the ``Content-Type`` header,
        or UTF-8 when there is none.

        Args:
            url: The page to download.

        Returns:
            The decoded response body.

        Raises:
            FetchError: If the TLS certificate check fails, the request fails
                in a way that is not retried, the server answers with a status
                that is not retried, every allowed attempt fails, or the body
                cannot be decoded.
        """
        attempts_allowed = self._settings.max_retries + 1
        # Why the previous attempt failed, and its Retry-After header if any.
        last_reason = ""
        last_retry_after: str | None = None

        for attempt_number in range(1, attempts_allowed + 1):
            if attempt_number > 1:
                retry_number = attempt_number - 1
                self._sleep(self._retry_wait(retry_number, last_retry_after))
            self._wait_for_turn()

            try:
                response = self._send_get(url)
            # SSLError is a kind of ConnectionError, so it must be caught first:
            # a certificate problem is never retried.
            except requests.exceptions.SSLError as error:
                raise FetchError(
                    f"TLS certificate check failed for {url}: {error}. "
                    "Certificate checks stay on, so this page cannot be downloaded."
                ) from error
            except (requests.ConnectionError, requests.Timeout) as error:
                last_reason = f"{type(error).__name__}: {error}"
                last_retry_after = None
                continue
            except requests.RequestException as error:
                raise FetchError(f"Request for {url} failed: {error}") from error

            status = response.status_code
            if 200 <= status <= 299:
                return self._decode_body(url, response)
            if status in self._settings.retry_status_codes:
                last_reason = f"HTTP status {status}"
                last_retry_after = response.headers.get("Retry-After")
                continue
            raise FetchError(f"{url} answered with HTTP status {status}, which is not retried.")

        raise FetchError(
            f"Gave up on {url} after {attempts_allowed} attempts. Last reason: {last_reason}"
        )

    def _wait_for_turn(self) -> None:
        """Sleep until delay plus jitter has passed since the previous attempt."""
        if self._last_request_monotonic is None:
            return
        required = self._settings.delay_seconds + self._random.uniform(
            0, self._settings.jitter_seconds
        )
        elapsed = self._clock() - self._last_request_monotonic
        if elapsed < required:
            self._sleep(required - elapsed)

    def _send_get(self, url: str) -> requests.Response:
        """Send one GET request and remember when it ended.

        Args:
            url: The page to download.

        Returns:
            The server's answer, whatever its status code.
        """
        try:
            # verify=True is passed every time, so certificate checks stay on
            # even if the session was set up with verify=False.
            return self._session.get(
                url,
                headers={"User-Agent": self._settings.user_agent},
                timeout=self._settings.timeout_seconds,
                verify=True,
            )
        finally:
            # Runs on success and on an exception alike; the exception still
            # goes up to the caller.
            self._last_request_monotonic = self._clock()

    def _retry_wait(self, retry_number: int, retry_after: str | None) -> float:
        """Return how long to wait before a retry.

        Args:
            retry_number: 1 for the first retry, 2 for the second, and so on.
            retry_after: The ``Retry-After`` header of the failed answer, or
                None when there was no header or no answer.

        Returns:
            The backoff value for this retry, or the server's ``Retry-After``
            seconds (capped) when that is longer. A ``Retry-After`` that is not
            a whole number of seconds, such as an HTTP date, is ignored (O-13).
        """
        backoff = self._settings.retry_backoff_seconds[retry_number - 1]
        if retry_after is None:
            return backoff
        value = retry_after.strip()
        if _RETRY_AFTER_SECONDS_PATTERN.fullmatch(value) is None:
            return backoff
        return max(backoff, min(float(value), self._settings.retry_after_cap_seconds))

    def _decode_body(self, url: str, response: requests.Response) -> str:
        """Decode the body with the charset from ``Content-Type``, or UTF-8.

        ``response.text`` is not used, because for ``text/html`` without a
        charset requests guesses ISO-8859-1, which would garble Malayalam text.

        Args:
            url: The page that was downloaded, for the error message.
            response: The successful answer.

        Returns:
            The body as text.

        Raises:
            FetchError: If the charset is unknown or the body is not valid in it.
        """
        # The standard library's email parser reads the charset parameter
        # correctly, including quoted values such as charset="utf-8".
        message = email.message.Message()
        message["content-type"] = response.headers.get("Content-Type", "")
        charset = message.get_content_charset() or _DEFAULT_CHARSET
        try:
            # Strict decoding: a wrong byte stops the run instead of becoming
            # a replacement character in the data.
            return response.content.decode(charset)
        except (UnicodeDecodeError, LookupError) as error:
            raise FetchError(f"Could not decode the page {url} as {charset}: {error}") from error
