"""Find the URLs of the pages to download (Next link, Last link or fallback range)."""

from lsg_scraper.config import FetchSettings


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
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer A")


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
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer A")


def fallback_page_urls(settings: FetchSettings) -> list[str]:
    """Build page URLs from the fallback page range in the settings.

    Used only when the first page has no Next link. Each page number from
    ``fallback_first_page`` to ``fallback_last_page`` (both included) is put
    into ``page_url_template`` at ``{page_number}``.

    Args:
        settings: The ``[fetch]`` settings of the site.

    Returns:
        The page URLs, in page order.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer A")
