"""Tests for the download step: robots.txt, the page loop and saved pages."""

import dataclasses
from pathlib import Path

import pytest

from lsg_scraper.config import SiteConfig, load_site_config
from lsg_scraper.fetching.errors import FetchError, RobotsDisallowedError
from lsg_scraper.fetching.page_cache import PageCache
from lsg_scraper.pipeline.download import download_pages
from lsg_scraper.pipeline.progress import ProgressSnapshot

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "lsgkerala_websites"
CONFIG = load_site_config(PROJECT_ROOT / "sites" / "lsgkerala_websites.toml")
ROBOTS_URL = "https://lsgkerala.gov.in/robots.txt"
ALLOW_ALL = "User-agent: *\nDisallow: /user/login\n"


def _url(number: int) -> str:
    return CONFIG.fetch.page_url_template.format(page_number=number)


def _html(text: str, next_number: int | None = None, last_number: int | None = None) -> str:
    links = ""
    if next_number is not None:
        links += f'<li class="pager__item--next"><a href="?page=%2C%2C%2C{next_number}">N</a></li>'
    if last_number is not None:
        links += f'<li class="pager__item--last"><a href="?page=%2C%2C%2C{last_number}">L</a></li>'
    return f"<html><body><p>{text}</p><ul>{links}</ul></body></html>"


class FakeWeb:
    """Serves fixed texts by URL and records every URL asked for."""

    def __init__(self, texts: dict[str, str]) -> None:
        self.texts = texts
        self.requested: list[str] = []

    def get_text(self, url: str) -> str:
        self.requested.append(url)
        if url not in self.texts:
            raise FetchError(f"{url} answered with HTTP status 404, which is not retried.")
        return self.texts[url]


class Recorder:
    """Keeps a copy of every snapshot it receives."""

    def __init__(self) -> None:
        self.snapshots: list[ProgressSnapshot] = []

    def report(self, snapshot: ProgressSnapshot) -> None:
        self.snapshots.append(dataclasses.replace(snapshot))

    def statuses(self) -> list[str]:
        texts: list[str] = []
        for snapshot in self.snapshots:
            if not texts or texts[-1] != snapshot.status_text:
                texts.append(snapshot.status_text)
        return texts


def _cache(tmp_path: Path) -> PageCache:
    return PageCache(tmp_path / "cache", "lsgkerala_websites", "2026-12-07T14-30-00")


def _with_fallback(first: int, last: int) -> SiteConfig:
    fetch = dataclasses.replace(CONFIG.fetch, fallback_first_page=first, fallback_last_page=last)
    return dataclasses.replace(CONFIG, fetch=fetch)


def _with_max_pages(max_pages: int) -> SiteConfig:
    fetch = dataclasses.replace(CONFIG.fetch, max_pages=max_pages)
    return dataclasses.replace(CONFIG, fetch=fetch)


def _three_pages() -> dict[str, str]:
    return {
        ROBOTS_URL: ALLOW_ALL,
        _url(0): _html("zero", next_number=1, last_number=2),
        _url(1): _html("one", next_number=2, last_number=2),
        _url(2): _html("two"),
    }


def test_follows_next_links_and_saves_every_page(tmp_path: Path) -> None:
    web = FakeWeb(_three_pages())
    snapshot = ProgressSnapshot()
    pages = download_pages(CONFIG, web, _cache(tmp_path), snapshot, Recorder())
    assert web.requested == [ROBOTS_URL, _url(0), _url(1), _url(2)]
    assert [page.number for page in pages] == [1, 2, 3]
    assert [page.url for page in pages] == [_url(0), _url(1), _url(2)]
    run_folder = tmp_path / "cache" / "lsgkerala_websites" / "2026-12-07T14-30-00"
    assert [page.saved_path for page in pages] == [
        run_folder / "page_000.html",
        run_folder / "page_001.html",
        run_folder / "page_002.html",
    ]
    for page in pages:
        assert page.html == web.texts[page.url]
        assert page.saved_path.read_text(encoding="utf-8") == page.html
    assert snapshot.pages_done == 3
    assert snapshot.pages_total == 3
    assert snapshot.current_url is None


def test_progress_texts_in_order(tmp_path: Path) -> None:
    recorder = Recorder()
    download_pages(CONFIG, FakeWeb(_three_pages()), _cache(tmp_path), ProgressSnapshot(), recorder)
    assert recorder.statuses() == [
        "Reading robots.txt",
        "Fetching page 1",
        "Fetching page 2 of 3",
        "Fetching page 3 of 3",
    ]
    fetching_page_2 = [s for s in recorder.snapshots if s.status_text == "Fetching page 2 of 3"]
    assert fetching_page_2[0].current_url == _url(1)
    assert fetching_page_2[0].pages_done == 1


def test_real_sample_pages(tmp_path: Path) -> None:
    first = (FIXTURES_DIR / "page_000.html").read_text(encoding="utf-8")
    last = (FIXTURES_DIR / "page_059.html").read_text(encoding="utf-8")
    web = FakeWeb({ROBOTS_URL: ALLOW_ALL, _url(0): first, _url(1): last})
    recorder = Recorder()
    pages = download_pages(CONFIG, web, _cache(tmp_path), ProgressSnapshot(), recorder)
    assert [page.url for page in pages] == [_url(0), _url(1)]
    # The Last link on page 0 points to page 59, so the run expects 60 pages.
    assert "Fetching page 2 of 60" in recorder.statuses()
    assert recorder.snapshots[-1].pages_total == 2


def test_robots_txt_that_cannot_be_read_stops_the_run(tmp_path: Path) -> None:
    pages = _three_pages()
    del pages[ROBOTS_URL]
    web = FakeWeb(pages)
    with pytest.raises(FetchError):
        download_pages(CONFIG, web, _cache(tmp_path), ProgressSnapshot(), Recorder())
    assert web.requested == [ROBOTS_URL]


def test_page_refused_by_robots_txt_is_never_requested(tmp_path: Path) -> None:
    texts = _three_pages()
    texts[ROBOTS_URL] = "User-agent: *\nDisallow: /en/website/\n"
    web = FakeWeb(texts)
    cache = _cache(tmp_path)
    with pytest.raises(RobotsDisallowedError):
        download_pages(CONFIG, web, cache, ProgressSnapshot(), Recorder())
    assert web.requested == [ROBOTS_URL]
    assert list(cache.run_directory.iterdir()) == []


def test_no_next_link_uses_the_fallback_range(tmp_path: Path) -> None:
    config = _with_fallback(0, 2)
    texts = {ROBOTS_URL: ALLOW_ALL, _url(0): _html("zero"), _url(1): _html("one")}
    texts[_url(2)] = _html("two")
    web = FakeWeb(texts)
    snapshot = ProgressSnapshot()
    pages = download_pages(config, web, _cache(tmp_path), snapshot, Recorder())
    assert web.requested == [ROBOTS_URL, _url(0), _url(1), _url(2)]
    assert [page.number for page in pages] == [1, 2, 3]
    assert snapshot.pages_total == 3


def test_fallback_range_must_start_with_the_first_page(tmp_path: Path) -> None:
    config = _with_fallback(1, 2)
    web = FakeWeb({ROBOTS_URL: ALLOW_ALL, _url(0): _html("zero")})
    with pytest.raises(FetchError):
        download_pages(config, web, _cache(tmp_path), ProgressSnapshot(), Recorder())
    assert web.requested == [ROBOTS_URL, _url(0)]


def test_next_link_back_to_a_read_page_stops_the_run(tmp_path: Path) -> None:
    texts = _three_pages()
    texts[_url(2)] = _html("two", next_number=1)
    web = FakeWeb(texts)
    with pytest.raises(FetchError, match="already read"):
        download_pages(CONFIG, web, _cache(tmp_path), ProgressSnapshot(), Recorder())
    assert web.requested == [ROBOTS_URL, _url(0), _url(1), _url(2)]


def test_more_than_max_pages_stops_the_run(tmp_path: Path) -> None:
    web = FakeWeb(_three_pages())
    with pytest.raises(FetchError, match="max_pages"):
        download_pages(_with_max_pages(2), web, _cache(tmp_path), ProgressSnapshot(), Recorder())
    assert web.requested == [ROBOTS_URL, _url(0), _url(1)]


def test_next_link_to_another_site_stops_the_run(tmp_path: Path) -> None:
    texts = _three_pages()
    texts[_url(1)] = '<li class="pager__item--next"><a href="https://example.com/x">N</a></li>'
    with pytest.raises(FetchError):
        download_pages(CONFIG, FakeWeb(texts), _cache(tmp_path), ProgressSnapshot(), Recorder())


def test_failed_page_keeps_the_pages_saved_so_far(tmp_path: Path) -> None:
    texts = _three_pages()
    del texts[_url(2)]
    cache = _cache(tmp_path)
    with pytest.raises(FetchError):
        download_pages(CONFIG, FakeWeb(texts), cache, ProgressSnapshot(), Recorder())
    assert sorted(path.name for path in cache.run_directory.iterdir()) == [
        "page_000.html",
        "page_001.html",
    ]
