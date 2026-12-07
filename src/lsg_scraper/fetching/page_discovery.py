"""Find the URLs of the pages to download (Next link, Last link or fallback range)."""

import urllib.parse

from bs4 import BeautifulSoup

from lsg_scraper.config import FetchSettings
from lsg_scraper.fetching.errors import FetchError


def find_next_page_url(html: str, current_url: str, next_link_selector: str) -> str | None:
    """Return the absolute URL of the pager's Next link, or None on the last page.

    The link's href is relative (for example ``?page=%2C%2C%2C1``), so it must
    be joined to ``current_url`` to get an absolute URL.

    Args:
        html: The HTML of the current page.
        current_url: The absolute URL the HTML came from.
        next_link_selector: CSS selector for the Next link.

    Returns:
        The absolute URL of the next page, or None if there is no Next link.

    Raises:
        FetchError: If the link leads to another site, or from ``https`` to ``http``.
    """
    return _find_link_url(html, current_url, next_link_selector)


def find_last_page_url(html: str, current_url: str, last_link_selector: str) -> str | None:
    """Return the absolute URL of the pager's Last link, or None if there is none.

    Like the Next link, the href is relative and is joined to ``current_url``.

    Args:
        html: The HTML of the current page.
        current_url: The absolute URL the HTML came from.
        last_link_selector: CSS selector for the Last link.

    Returns:
        The absolute URL of the last page, or None if there is no Last link.

    Raises:
        FetchError: If the link leads to another site, or from ``https`` to ``http``.
    """
    return _find_link_url(html, current_url, last_link_selector)


def fallback_page_urls(settings: FetchSettings) -> list[str]:
    """Build page URLs from the fallback page range in the settings.

    Used only when the first page has no Next link. Each page number from
    ``fallback_first_page`` to ``fallback_last_page`` (both included) is put
    into ``page_url_template`` at ``{page_number}``.

    Args:
        settings: The ``[fetch]`` settings of the site.

    Returns:
        The page URLs, in page order.
    """
    # range() stops before its end value, so + 1 includes the last page.
    return [
        settings.page_url_template.format(page_number=number)
        for number in range(settings.fallback_first_page, settings.fallback_last_page + 1)
    ]


def _find_link_url(html: str, current_url: str, selector: str) -> str | None:
    """Return the absolute URL of the first link that matches ``selector``.

    Args:
        html: The HTML of the current page.
        current_url: The absolute URL the HTML came from.
        selector: CSS selector for the link.

    Returns:
        The absolute URL, or None if no link matches or the link has no href.

    Raises:
        FetchError: If the link leads to another site, or from ``https`` to ``http``.
    """
    soup = BeautifulSoup(html, "html.parser")
    link = soup.select_one(selector)
    if link is None:
        return None

    # get() can also return a list for some attributes, or None when missing,
    # so only a non-empty string counts as a link.
    href = link.get("href")
    if not isinstance(href, str) or not href.strip():
        return None

    absolute = urllib.parse.urljoin(current_url, href.strip())

    # The run must stay on the site it started on (O-17). Comparing the scheme
    # too means a link from https to http is refused as well.
    current_parts = urllib.parse.urlsplit(current_url)
    absolute_parts = urllib.parse.urlsplit(absolute)
    if (absolute_parts.scheme, absolute_parts.netloc) != (
        current_parts.scheme,
        current_parts.netloc,
    ):
        raise FetchError(f"The link {absolute} leaves the site of {current_url}.")
    return absolute
