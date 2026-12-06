"""A polite HTTP client: one request at a time, with waits and retries."""

import random
import time
from collections.abc import Callable

import requests

from lsg_scraper.config import FetchSettings


class PoliteHttpClient:
    """Downloads pages one at a time, following the politeness rules (spec section 6).

    The session, the sleep function and the random source can be replaced in
    tests, so tests never wait for real and never touch the network.
    """

    def __init__(
        self,
        settings: FetchSettings,
        session: requests.Session | None = None,
        sleep: Callable[[float], None] = time.sleep,
        random_source: random.Random | None = None,
    ) -> None:
        """Store the settings and helpers.

        Args:
            settings: The ``[fetch]`` settings of the site.
            session: HTTP session to use. A new one is made when None.
            sleep: Function that waits a number of seconds. Tests pass a fake.
            random_source: Source of the random jitter. Tests pass a seeded one.
        """
        self._settings = settings
        self._session = session if session is not None else requests.Session()
        self._sleep = sleep
        self._random = random_source if random_source is not None else random.Random()
        # Time of the previous request (time.monotonic), used to space requests out.
        self._last_request_monotonic: float | None = None

    def get_text(self, url: str) -> str:
        """Download ``url`` politely and return the response body as text.

        Sprint 1 must:

        - Wait so that at least ``delay_seconds`` plus a random
          0..``jitter_seconds`` pass since the previous request.
        - Send a GET with the ``user_agent`` header and ``timeout_seconds``.
        - Keep TLS certificate verification on. Never switch it off.
        - Retry at most ``max_retries`` times, only for connection errors,
          timeouts and ``retry_status_codes``, waiting ``retry_backoff_seconds``
          before each retry, or the server's ``Retry-After`` value capped at
          ``retry_after_cap_seconds``.
        - Treat any other error as final.

        Args:
            url: The page to download.

        Returns:
            The decoded response body.

        Raises:
            FetchError: If the page cannot be downloaded after the allowed retries,
                or the server answers with a status that is not retried.
        """
        raise NotImplementedError("Sprint 1: Engineer A")
