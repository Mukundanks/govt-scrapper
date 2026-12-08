"""Tests for the web UI's page files: the template, the script and the styles.

These read the files directly, so they need neither the Flask app nor a browser.
"""

import re
from pathlib import Path

import jinja2
import pytest

WEB_DIR = Path(__file__).resolve().parents[1] / "src" / "lsg_scraper" / "web"
TEMPLATE = WEB_DIR / "templates" / "index.html"
SCRIPT = WEB_DIR / "static" / "app.js"
STYLES = WEB_DIR / "static" / "style.css"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _fake_url_for(endpoint: str, filename: str) -> str:
    return f"/{endpoint}/{filename}"


def _render(site_ids: list[str]) -> str:
    environment = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TEMPLATE.parent),
        autoescape=True,
        undefined=jinja2.StrictUndefined,
    )
    environment.globals["url_for"] = _fake_url_for
    return environment.get_template(TEMPLATE.name).render(site_ids=site_ids)


def test_page_loads_its_script_and_styles_from_static() -> None:
    page = _render(["a_site"])
    assert '<script src="/static/app.js" defer></script>' in page
    assert '<link rel="stylesheet" href="/static/style.css">' in page


def test_page_lists_every_site_id_escaped() -> None:
    page = _render(["a_site", "b<x>"])
    assert '<option value="a_site">a_site</option>' in page
    assert '<option value="b&lt;x&gt;">b&lt;x&gt;</option>' in page
    assert '<button id="start-button" type="button">Start</button>' in page


def test_page_without_sites_disables_start() -> None:
    page = _render([])
    assert "<option" not in page
    assert '<button id="start-button" type="button" disabled>Start</button>' in page
    assert "No site settings files were found" in page


def test_page_has_no_inline_script_or_event_handlers() -> None:
    page = _render(["a_site"])
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", page, flags=re.DOTALL)
    assert scripts == [""]
    assert re.search(r"\son[a-z]+\s*=", page) is None
    assert "<style" not in page
    assert "style=" not in page


@pytest.mark.parametrize("path", [TEMPLATE, SCRIPT, STYLES], ids=lambda path: path.name)
def test_files_load_nothing_from_other_websites(path: Path) -> None:
    text = _read(path).lower()
    assert "http:" not in text
    assert "https:" not in text
    assert "//cdn" not in text
    assert "@import" not in text


def test_script_shows_text_only_as_text() -> None:
    script = _read(SCRIPT)
    for forbidden in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
        assert forbidden not in script


def test_every_element_the_script_uses_is_on_the_page() -> None:
    used_ids = set(re.findall(r'byId\("([a-z-]+)"\)', _read(SCRIPT)))
    page_ids = set(re.findall(r'\sid="([a-z-]+)"', _render(["a_site"])))
    assert used_ids
    assert used_ids <= page_ids


def test_script_follows_the_web_contract() -> None:
    script = _read(SCRIPT)
    assert "const POLL_INTERVAL_MS = 1000;" in script
    assert 'const START_HEADER = "X-LSG-Scraper";' in script
    assert 'const START_HEADER_VALUE = "start";' in script
    assert 'fetch("/status"' in script
    assert 'fetch("/start"' in script
    assert '"Content-Type": "application/json"' in script
    assert script.startswith('"use strict";\n')
    for field in (
        "state",
        "status_text",
        "pages_done",
        "pages_total",
        "current_url",
        "rows_collected",
        "expected_total_rows",
        "prefix_counts",
        "columns",
        "rows",
        "result_message",
        "checks",
    ):
        assert f"status.{field}" in script


def test_styles_colour_matches_green_and_mismatches_red() -> None:
    styles = _read(STYLES)
    assert re.search(r"\.match\s*\{\s*background: #dafbe1;", styles)
    assert re.search(r"\.mismatch\s*\{\s*background: #ffebe9;", styles)
