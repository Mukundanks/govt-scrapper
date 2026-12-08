"""The download step of a run: read robots.txt, then download and save every page.

The pages are found the way spec section 6 describes. Page 1 is the
``first_page_url`` of the settings. If it has a Next link, the Next links are
followed from page to page until a page has none. If page 1 has no Next link,
the fallback page range from the settings is used instead.

Every page is checked against robots.txt before it is requested, and saved
under ``cache/`` as soon as it arrives, so the pages read so far are kept even
when a later page fails. The result is a list of ``RunPage`` for the check
step (``finish.py``).
"""

from lsg_scraper.config import SiteConfig
from lsg_scraper.fetching.errors import FetchError, RobotsDisallowedError
from lsg_scraper.fetching.page_cache import PageCache
from lsg_scraper.fetching.page_discovery import (
    fallback_page_urls,
    find_last_page_url,
    find_next_page_url,
)
from lsg_scraper.fetching.robots import RobotsPolicy, robots_url_for
from lsg_scraper.pipeline.progress import ProgressReporter, ProgressSnapshot
from lsg_scraper.pipeline.run_types import RunPage, TextGetter


def download_pages(
    config: SiteConfig,
    client: TextGetter,
    cache: PageCache,
    snapshot: ProgressSnapshot,
    reporter: ProgressReporter,
) -> list[RunPage]:
    """Read robots.txt, then download and save every page of one site.

    Progress is written into ``snapshot`` and sent to ``reporter`` after each
    change: the status text, the page being downloaded, the pages done and,
    once known, the total number of pages.

    Args:
        config: The site's settings; only the ``[fetch]`` table is used.
        client: Downloads a URL and returns its text, for example ``PoliteHttpClient``.
        cache: Saves each page of this run as ``page_<nnn>.html``.
        snapshot: The run's progress, updated in place.
        reporter: Receives ``snapshot`` after every change.

    Returns:
        The downloaded pages in order, numbered from 1.

    Raises:
        FetchError: If robots.txt or a page cannot be downloaded, a Next link
            leaves the site or leads back to a page already read, there are
            more than ``max_pages`` pages, or the fallback range does not start
            with the first page.
        RobotsDisallowedError: If robots.txt does not allow a page. The page
            is not requested.
        OSError: If a page cannot be saved.
        FileExistsError: If a page of this run was already saved.
        ValueError: If ``first_page_url`` is not an absolute ``http`` or
            ``https`` URL, or the run reaches more than 1000 pages (the
            limit of saved page names) because ``max_pages`` is higher.
    """
    fetch = config.fetch

    # Client decision O-25: if robots.txt cannot be downloaded for any reason,
    # the run stops. get_text raises FetchError, and it is not caught here.
    snapshot.status_text = "Reading robots.txt"
    reporter.report(snapshot)
    robots_txt = client.get_text(robots_url_for(fetch.first_page_url))
    policy = RobotsPolicy(robots_txt, fetch.user_agent)

    downloader = _PageDownloader(policy, client, cache, snapshot, reporter)
    first_page = downloader.download(fetch.first_page_url)

    # The Last link on page 1 tells how many pages to expect, but only for the
    # progress display: it is used only if it matches a page of the fallback
    # range, whose position then gives the total (page 59 is the 60th page).
    fallback = fallback_page_urls(fetch)
    last_url = find_last_page_url(first_page.html, first_page.url, fetch.last_link_selector)
    if last_url is not None and last_url in fallback:
        snapshot.pages_total = fallback.index(last_url) + 1

    next_url = find_next_page_url(first_page.html, first_page.url, fetch.next_link_selector)
    if next_url is not None:
        _follow_next_links(next_url, downloader, fetch.next_link_selector, fetch.max_pages)
    else:
        _download_fallback_range(
            fallback, downloader, fetch.first_page_url, fetch.max_pages, snapshot
        )

    snapshot.pages_total = len(downloader.pages)
    snapshot.current_url = None
    reporter.report(snapshot)
    return downloader.pages


class _PageDownloader:
    """Downloads and saves one page at a time, and keeps the pages read so far."""

    def __init__(
        self,
        policy: RobotsPolicy,
        client: TextGetter,
        cache: PageCache,
        snapshot: ProgressSnapshot,
        reporter: ProgressReporter,
    ) -> None:
        """Keep what every page download needs.

        Args:
            policy: The rules of the site's robots.txt.
            client: Downloads a URL and returns its text.
            cache: Saves each page of this run.
            snapshot: The run's progress, updated in place.
            reporter: Receives ``snapshot`` after every change.
        """
        self._policy = policy
        self._client = client
        self._cache = cache
        self._snapshot = snapshot
        self._reporter = reporter
        self.pages: list[RunPage] = []

    def has_downloaded(self, url: str) -> bool:
        """Return True if ``url`` was already downloaded in this run.

        Args:
            url: The absolute URL of a page.

        Returns:
            True if one of the pages read so far came from ``url``.
        """
        return any(page.url == url for page in self.pages)

    def download(self, url: str) -> RunPage:
        """Check ``url`` against robots.txt, download it, save it and keep it.

        Args:
            url: The absolute URL of the next page.

        Returns:
            The page, numbered one after the pages read so far.

        Raises:
            RobotsDisallowedError: If robots.txt does not allow ``url``.
            FetchError: If the page cannot be downloaded.
            OSError: If the page cannot be saved.
        """
        # Checked before anything is requested: a refused page is never asked for.
        if not self._policy.is_allowed(url):
            raise RobotsDisallowedError(f"robots.txt does not allow downloading {url}.")

        number = len(self.pages) + 1
        snapshot = self._snapshot
        if snapshot.pages_total is None:
            snapshot.status_text = f"Fetching page {number}"
        else:
            snapshot.status_text = f"Fetching page {number} of {snapshot.pages_total}"
        snapshot.current_url = url
        self._reporter.report(snapshot)

        html = self._client.get_text(url)
        # The cache counts pages from 0 (page_000.html), the run counts from 1.
        saved_path = self._cache.save(number - 1, html)
        page = RunPage(number, url, saved_path, html)
        self.pages.append(page)

        snapshot.pages_done = number
        self._reporter.report(snapshot)
        return page


def _follow_next_links(
    next_url: str, downloader: _PageDownloader, next_link_selector: str, max_pages: int
) -> None:
    """Download pages by following Next links until a page has none.

    Args:
        next_url: The Next link of page 1, already absolute.
        downloader: Downloads the pages and holds those read so far.
        next_link_selector: CSS selector for the Next link.
        max_pages: The most pages one run may download.

    Raises:
        FetchError: If a Next link leads back to a page already read, leaves
            the site, or there would be more than ``max_pages`` pages.
        RobotsDisallowedError: If robots.txt does not allow a page.
    """
    url: str | None = next_url
    while url is not None:
        # A Next link back to a page already read would loop for ever.
        if downloader.has_downloaded(url):
            raise FetchError(f"The Next link leads to {url}, which was already read in this run.")
        if len(downloader.pages) >= max_pages:
            raise FetchError(
                f"The site has more pages than max_pages ({max_pages}) in the settings."
            )
        page = downloader.download(url)
        # The Next link is relative, so it is joined to this page's own URL.
        url = find_next_page_url(page.html, page.url, next_link_selector)


def _download_fallback_range(
    fallback: list[str],
    downloader: _PageDownloader,
    first_page_url: str,
    max_pages: int,
    snapshot: ProgressSnapshot,
) -> None:
    """Download the rest of the fallback page range (spec section 6).

    Used only when page 1 has no Next link. Page 1 is already downloaded, so
    it must be the first page of the range. Fallback pages do not follow Next links.

    Args:
        fallback: The page URLs of the fallback range, in order.
        downloader: Downloads the pages and holds those read so far.
        first_page_url: The URL page 1 came from.
        max_pages: The most pages one run may download.
        snapshot: The run's progress; its ``pages_total`` is set to the range's length.

    Raises:
        FetchError: If the range does not start with ``first_page_url``, or
            has more than ``max_pages`` pages.
        RobotsDisallowedError: If robots.txt does not allow a page.
    """
    if not fallback or fallback[0] != first_page_url:
        raise FetchError(
            f"Page 1 ({first_page_url}) has no Next link, and the fallback page range "
            "in the settings does not start with it."
        )
    if len(fallback) > max_pages:
        raise FetchError(
            f"The fallback page range has {len(fallback)} pages, "
            f"more than max_pages ({max_pages}) in the settings."
        )
    # The next report ("Fetching page 2 of ...") shows this total.
    snapshot.pages_total = len(fallback)
    for url in fallback[1:]:
        downloader.download(url)
