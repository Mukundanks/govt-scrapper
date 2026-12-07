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
