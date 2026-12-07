"""Tests for saving downloaded pages and reading a saved run back."""

from pathlib import Path

import pytest

from lsg_scraper.fetching.page_cache import PageCache, load_saved_run

SITE_ID = "lsgkerala_websites"
RUN = "2026-12-07T14-30-00"


def test_run_directory_is_created(tmp_path: Path) -> None:
    cache = PageCache(tmp_path / "cache", SITE_ID, RUN)
    assert cache.run_directory == tmp_path / "cache" / SITE_ID / RUN
    assert cache.run_directory.is_dir()


def test_existing_run_directory_is_refused(tmp_path: Path) -> None:
    PageCache(tmp_path, SITE_ID, RUN)
    with pytest.raises(FileExistsError):
        PageCache(tmp_path, SITE_ID, RUN)


@pytest.mark.parametrize("name", ["", "..", "a/b", "a\\b", "C:x", " run"])
def test_unsafe_folder_names_are_refused(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError, match="plain folder name"):
        PageCache(tmp_path, SITE_ID, name)
    with pytest.raises(ValueError, match="plain folder name"):
        PageCache(tmp_path, name, RUN)


def test_save_uses_three_digit_names(tmp_path: Path) -> None:
    cache = PageCache(tmp_path, SITE_ID, RUN)
    assert cache.save(7, "<html>7</html>").name == "page_007.html"
    assert cache.save(59, "<html>59</html>").name == "page_059.html"


def test_page_is_saved_exactly_as_received(tmp_path: Path) -> None:
    html = "<p>line one\nline two\r\nഅടാട്ട്</p>\n"
    path = PageCache(tmp_path, SITE_ID, RUN).save(0, html)
    assert path.read_bytes() == html.encode("utf-8")


def test_saving_a_page_twice_is_refused(tmp_path: Path) -> None:
    cache = PageCache(tmp_path, SITE_ID, RUN)
    cache.save(3, "<html>first</html>")
    with pytest.raises(FileExistsError):
        cache.save(3, "<html>second</html>")


@pytest.mark.parametrize("page_index", [-1, 1000])
def test_page_index_out_of_range_is_refused(tmp_path: Path, page_index: int) -> None:
    with pytest.raises(ValueError, match="page_index"):
        PageCache(tmp_path, SITE_ID, RUN).save(page_index, "<html></html>")


def test_saved_run_reads_back_in_page_order(tmp_path: Path) -> None:
    cache = PageCache(tmp_path, SITE_ID, RUN)
    pages = {10: "<p>ten\r\n</p>", 2: "<p>two</p>", 0: "<p>zero</p>"}
    for page_index, html in pages.items():
        cache.save(page_index, html)
    (cache.run_directory / "notes.txt").write_text("not a page", encoding="utf-8")
    assert load_saved_run(cache.run_directory) == sorted(pages.items())


def test_missing_saved_run_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_saved_run(tmp_path / "no_such_run")
