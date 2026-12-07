"""Tests for reading robots.txt."""

import pytest

from lsg_scraper.fetching.robots import RobotsPolicy, robots_url_for

USER_AGENT = "lsg-scraper/0.1"
LIST_URL = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"

# Shaped like the site's robots.txt as checked on 2026-12-06 (spec section 3).
SITE_ROBOTS = """\
User-agent: *
Disallow: /admin/
Disallow: /search/
Disallow: /user/login
"""


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (LIST_URL, "https://lsgkerala.gov.in/robots.txt"),
        ("https://example.org/a/b?x=1#top", "https://example.org/robots.txt"),
        ("http://example.org:8080/a", "http://example.org:8080/robots.txt"),
    ],
    ids=["site", "path-query-fragment", "port"],
)
def test_robots_url_for(url: str, expected: str) -> None:
    assert robots_url_for(url) == expected


@pytest.mark.parametrize("url", ["/en/website/web", "ftp://example.org/a", "example.org/a"])
def test_robots_url_for_refuses_non_http_urls(url: str) -> None:
    with pytest.raises(ValueError, match="absolute"):
        robots_url_for(url)


def test_list_page_is_allowed() -> None:
    assert RobotsPolicy(SITE_ROBOTS, USER_AGENT).is_allowed(LIST_URL)


def test_disallowed_path_is_refused() -> None:
    policy = RobotsPolicy(SITE_ROBOTS, USER_AGENT)
    assert not policy.is_allowed("https://lsgkerala.gov.in/admin/settings")


def test_rule_for_this_tool_by_name_is_obeyed() -> None:
    # robots.txt names the tool without its version; the rule still applies.
    robots = "User-agent: lsg-scraper\nDisallow: /\n\nUser-agent: *\nDisallow:\n"
    assert not RobotsPolicy(robots, USER_AGENT).is_allowed(LIST_URL)


def test_empty_robots_txt_allows_everything() -> None:
    assert RobotsPolicy("", USER_AGENT).is_allowed(LIST_URL)
