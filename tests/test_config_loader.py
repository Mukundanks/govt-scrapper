"""Tests for loading and checking site settings files."""

import shutil
from pathlib import Path

import pytest

from lsg_scraper.config import (
    ColumnKind,
    ConfigError,
    SiteConfig,
    find_site_config,
    load_site_config,
)
from lsg_scraper.config.loader import MAX_PAGES_LIMIT, RESERVED_CHANGE_TYPES
from lsg_scraper.fetching.page_cache import PageCache
from lsg_scraper.output.ledger import ChangeType

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SITES_DIR = PROJECT_ROOT / "sites"
REAL_SETTINGS = SITES_DIR / "lsgkerala_websites.toml"


def _write_modified(tmp_path: Path, old: str, new: str) -> Path:
    """Write a copy of the real settings file with one piece of text replaced."""
    text = REAL_SETTINGS.read_text(encoding="utf-8")
    # Fail loudly if the test's "old" text is not in the file (a broken test).
    assert text.count(old) == 1, f"test setup: {old!r} must appear exactly once"
    # The copy keeps the real file name so rule 17 (site id equals file name) passes.
    path = tmp_path / REAL_SETTINGS.name
    path.write_text(text.replace(old, new), encoding="utf-8")
    return path


def _expect_error(path: Path, key: str) -> ConfigError:
    """Load ``path``, expect a ConfigError for ``key``, and return it."""
    with pytest.raises(ConfigError) as caught:
        load_site_config(path)
    error = caught.value
    assert error.key == key, f"expected key {key!r}, got {error.key!r}: {error}"
    # The message must name both the file and the key.
    assert str(path) in str(error)
    assert key in str(error)
    return error


# ---------------------------------------------------------------------------
# The real settings file
# ---------------------------------------------------------------------------


@pytest.fixture
def real_config() -> SiteConfig:
    return load_site_config(REAL_SETTINGS)


def test_real_site_id(real_config: SiteConfig) -> None:
    assert real_config.site.id == "lsgkerala_websites"
    assert real_config.source_path == REAL_SETTINGS


def test_real_first_page_url(real_config: SiteConfig) -> None:
    assert real_config.fetch.first_page_url == (
        "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"
    )


def test_real_fetch_values(real_config: SiteConfig) -> None:
    assert real_config.fetch.fallback_last_page == 59
    assert real_config.fetch.delay_seconds == 5.0
    assert real_config.fetch.retry_backoff_seconds == (10.0, 20.0, 40.0)


def test_real_columns_in_order(real_config: SiteConfig) -> None:
    names = [column.name for column in real_config.columns]
    assert names == ["Slno", "Localbody Name", "Localbody Code", "Website"]
    assert real_config.columns[0].kind is ColumnKind.ROW_NUMBER


def test_real_website_template(real_config: SiteConfig) -> None:
    website = real_config.columns[3]
    assert website.name == "Website"
    assert website.template == "https://{text}/"


def test_real_validation_values(real_config: SiteConfig) -> None:
    assert real_config.validation.expected_total_rows == 1200
    assert real_config.validation.expected_prefix_counts == (
        ("B", 152),
        ("C", 6),
        ("D", 14),
        ("G", 941),
        ("M", 87),
    )


def test_real_output_values(real_config: SiteConfig) -> None:
    assert real_config.output.encoding == "utf-8-sig"
    assert real_config.output.ledger_tracked_columns == (
        ("Localbody Name", "name_changed"),
        ("Website", "website_changed"),
    )


# ---------------------------------------------------------------------------
# Reading errors: missing key, unknown key, wrong type, invalid TOML
# ---------------------------------------------------------------------------


def test_missing_key(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_pages = 100\n", "")
    _expect_error(path, "fetch.max_pages")


def test_missing_table(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path,
        '[site]\nid = "lsgkerala_websites"\n',
        'id = "lsgkerala_websites"\n',
    )
    # Without the [site] header, "id" lands in the top level as an unknown key,
    # but the missing "site" table is reported first.
    _expect_error(path, "site")


def test_unknown_key(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path, "delay_seconds = 5.0\n", "delay_seconds = 5.0\ndelay_second = 5.0\n"
    )
    _expect_error(path, "fetch.delay_second")


def test_unknown_key_in_column(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path, 'template = "https://{text}/"\n', 'template = "https://{text}/"\ncolour = "red"\n'
    )
    _expect_error(path, "columns[3].colour")


def test_wrong_type(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_pages = 100", 'max_pages = "100"')
    _expect_error(path, "fetch.max_pages")


def test_wrong_type_in_list(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "[429, 500,", '["429", 500,')
    _expect_error(path, "fetch.retry_status_codes[0]")


def test_bool_is_not_an_int(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_retries = 3", "max_retries = true")
    _expect_error(path, "fetch.max_retries")


def test_bool_is_not_a_float(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "delay_seconds = 5.0", "delay_seconds = true")
    _expect_error(path, "fetch.delay_seconds")


def test_int_is_accepted_for_float(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "delay_seconds = 5.0", "delay_seconds = 5")
    config = load_site_config(path)
    assert config.fetch.delay_seconds == 5.0
    assert isinstance(config.fetch.delay_seconds, float)


def test_invalid_toml(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "[fetch]", "[fetch")
    error = _expect_error(path, "(toml syntax)")
    assert "invalid TOML" in str(error)


def test_unknown_column_kind(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'kind = "row_number"\n', 'kind = "counter"\n')
    _expect_error(path, "columns[0].kind")


# ---------------------------------------------------------------------------
# Checking rules
# ---------------------------------------------------------------------------


def test_rule_5_backoff_count_must_match_retries(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path,
        "retry_backoff_seconds = [10.0, 20.0, 40.0]",
        "retry_backoff_seconds = [10.0, 20.0]",
    )
    _expect_error(path, "fetch.retry_backoff_seconds")


def test_rule_5_negative_retries(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_retries = 3", "max_retries = -1")
    _expect_error(path, "fetch.max_retries")


def test_rule_9_no_row_number_column(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'kind = "row_number"\n', 'kind = "cell_text"\n')
    error = _expect_error(path, "columns")
    assert "row_number" in str(error)


def test_rule_9_two_row_number_columns(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path,
        '[[columns]]\nname = "Website"\nkind = "cell_text"\nsource_header = "Website"\n'
        'template = "https://{text}/"\n',
        '[[columns]]\nname = "Row"\nkind = "row_number"\n',
    )
    _expect_error(path, "columns")


def test_rule_9_row_number_with_template(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path, 'kind = "row_number"\n', 'kind = "row_number"\ntemplate = "{text}"\n'
    )
    _expect_error(path, "columns[0].template")


def test_rule_10_unknown_template_field(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'template = "https://{text}/"', 'template = "https://{host}/"')
    _expect_error(path, "columns[3].template")


def test_rule_10_template_without_text(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'template = "https://{text}/"', 'template = "https://x/"')
    _expect_error(path, "columns[3].template")


def test_rule_10_broken_template(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'template = "https://{text}/"', 'template = "https://{text/"')
    _expect_error(path, "columns[3].template")


def test_rule_10_source_header_not_in_expected_headers(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'source_header = "Website"', 'source_header = "Web site"')
    _expect_error(path, "columns[3].source_header")


def test_rule_10_cell_text_without_source_header(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'source_header = "Website"\n', "")
    _expect_error(path, "columns[3].source_header")


def test_rule_11_sort_by_must_be_cell_text(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'sort_by = "Localbody Code"', 'sort_by = "Slno"')
    _expect_error(path, "output.sort_by")


def test_rule_11_tracked_column_must_exist(tmp_path: Path) -> None:
    path = _write_modified(
        tmp_path, '"Website" = "website_changed"', '"Web site" = "website_changed"'
    )
    _expect_error(path, "output.ledger_tracked_columns.Web site")


def test_rule_14_counts_must_add_up(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "B = 152", "B = 151")
    error = _expect_error(path, "validation.expected_prefix_counts")
    assert "1199" in str(error)


def test_rule_14_prefix_must_be_one_uppercase_letter(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "C = 6", "c = 6")
    _expect_error(path, "validation.expected_prefix_counts.c")


def test_rule_14_count_must_not_be_negative(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "C = 6\nD = 14", "C = -6\nD = 26")
    _expect_error(path, "validation.expected_prefix_counts.C")


def test_rule_17_site_id_must_match_file_name(tmp_path: Path) -> None:
    path = tmp_path / "other_site.toml"
    path.write_text(REAL_SETTINGS.read_text(encoding="utf-8"), encoding="utf-8")
    error = _expect_error(path, "site.id")
    assert "other_site" in str(error)
    assert "lsgkerala_websites" in str(error)


@pytest.mark.parametrize("change_type", ["Website Changed", "", "Website_changed"])
def test_rule_18_change_type_must_be_well_formed(tmp_path: Path, change_type: str) -> None:
    path = _write_modified(
        tmp_path, '"Website" = "website_changed"', f'"Website" = "{change_type}"'
    )
    _expect_error(path, "output.ledger_tracked_columns.Website")


@pytest.mark.parametrize("change_type", ["initial_load", "added", "removed", "no_changes"])
def test_rule_18_change_type_must_not_be_built_in(tmp_path: Path, change_type: str) -> None:
    path = _write_modified(
        tmp_path, '"Website" = "website_changed"', f'"Website" = "{change_type}"'
    )
    error = _expect_error(path, "output.ledger_tracked_columns.Website")
    assert "built-in" in str(error)


def test_rule_18_reserved_names_match_the_ledger() -> None:
    assert {change_type.value for change_type in ChangeType} == RESERVED_CHANGE_TYPES


@pytest.mark.parametrize(
    "directory", ["", "../output", "output/../../x", "/output", "C:/output", "C:output"]
)
def test_rule_19_directory_must_stay_inside_the_project(tmp_path: Path, directory: str) -> None:
    path = _write_modified(tmp_path, 'directory = "output"', f'directory = "{directory}"')
    _expect_error(path, "output.directory")


@pytest.mark.parametrize(
    ("key", "old_line", "new_value"),
    [
        ("csv_file_name", 'csv_file_name = "localbody_codes_and_names.csv"', "sub/x.csv"),
        ("csv_file_name", 'csv_file_name = "localbody_codes_and_names.csv"', "../x.csv"),
        ("csv_file_name", 'csv_file_name = "localbody_codes_and_names.csv"', ".."),
        ("csv_file_name", 'csv_file_name = "localbody_codes_and_names.csv"', ".hidden.csv"),
        ("csv_file_name", 'csv_file_name = "localbody_codes_and_names.csv"', ""),
        (
            "ledger_file_name",
            'ledger_file_name = "localbody_codes_and_names_ledger.csv"',
            "../x.csv",
        ),
        (
            "ledger_file_name",
            'ledger_file_name = "localbody_codes_and_names_ledger.csv"',
            "a b.csv",
        ),
    ],
)
def test_rule_19_file_names_must_be_plain(
    tmp_path: Path, key: str, old_line: str, new_value: str
) -> None:
    path = _write_modified(tmp_path, old_line, f'{key} = "{new_value}"')
    _expect_error(path, f"output.{key}")


def test_rule_19_nested_relative_directory_is_accepted(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, 'directory = "output"', 'directory = "data/output"')
    assert load_site_config(path).output.directory == "data/output"


def test_rule_20_change_types_must_differ(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, '"Website" = "website_changed"', '"Website" = "name_changed"')
    error = _expect_error(path, "output.ledger_tracked_columns")
    assert "name_changed" in str(error)


_CSV_LINE = 'csv_file_name = "localbody_codes_and_names.csv"'
_LEDGER_LINE = 'ledger_file_name = "localbody_codes_and_names_ledger.csv"'
_RULE_21_REFUSED = [
    ("csv_file_name", _CSV_LINE, "con.csv"),
    ("csv_file_name", _CSV_LINE, "CON.csv"),
    ("csv_file_name", _CSV_LINE, "nul"),
    ("csv_file_name", _CSV_LINE, "com1.csv"),
    ("csv_file_name", _CSV_LINE, "lpt9.backup.csv"),
    ("csv_file_name", _CSV_LINE, "Aux.csv"),
    ("ledger_file_name", _LEDGER_LINE, "prn.csv"),
    ("ledger_file_name", _LEDGER_LINE, "com0.csv"),
]


@pytest.mark.parametrize(
    ("key", "old_line", "new_value"),
    _RULE_21_REFUSED,
    ids=[new_value for _, _, new_value in _RULE_21_REFUSED],
)
def test_rule_21_reserved_device_names_are_refused(
    tmp_path: Path, key: str, old_line: str, new_value: str
) -> None:
    path = _write_modified(tmp_path, old_line, f'{key} = "{new_value}"')
    error = _expect_error(path, f"output.{key}")
    assert "reserved" in str(error)


_RULE_21_ACCEPTED = ["console.csv", "com10.csv", "nullable.csv", "contacts.csv"]


@pytest.mark.parametrize("value", _RULE_21_ACCEPTED, ids=_RULE_21_ACCEPTED)
def test_rule_21_similar_names_are_accepted(tmp_path: Path, value: str) -> None:
    path = _write_modified(tmp_path, _CSV_LINE, f'csv_file_name = "{value}"')
    assert load_site_config(path).output.csv_file_name == value


_RULE_22_SAME_NAMES = ["localbody_codes_and_names.csv", "LOCALBODY_CODES_AND_NAMES.CSV"]


@pytest.mark.parametrize("value", _RULE_22_SAME_NAMES, ids=_RULE_22_SAME_NAMES)
def test_rule_22_file_names_must_differ(tmp_path: Path, value: str) -> None:
    path = _write_modified(tmp_path, _LEDGER_LINE, f'ledger_file_name = "{value}"')
    _expect_error(path, "output.ledger_file_name")


_RULE_23_REFUSED = ["con", "CON", "data/nul", "com1.d/output", "data/lpt9", "prn /data"]


@pytest.mark.parametrize("directory", _RULE_23_REFUSED, ids=_RULE_23_REFUSED)
def test_rule_23_reserved_device_names_in_directory_are_refused(
    tmp_path: Path, directory: str
) -> None:
    path = _write_modified(tmp_path, 'directory = "output"', f'directory = "{directory}"')
    error = _expect_error(path, "output.directory")
    assert "reserved" in str(error)


_RULE_23_ACCEPTED = ["console", "data/com10", "nullable/output", "contacts/data", "."]


@pytest.mark.parametrize("directory", _RULE_23_ACCEPTED, ids=_RULE_23_ACCEPTED)
def test_rule_23_similar_directory_names_are_accepted(tmp_path: Path, directory: str) -> None:
    path = _write_modified(tmp_path, 'directory = "output"', f'directory = "{directory}"')
    assert load_site_config(path).output.directory == directory


_RULE_24_REFUSED = [
    ("csv_file_name", _CSV_LINE, "x.csv."),
    ("csv_file_name", _CSV_LINE, "x.csv-"),
    ("csv_file_name", _CSV_LINE, "x.csv_"),
    ("csv_file_name", _CSV_LINE, "data."),
    ("ledger_file_name", _LEDGER_LINE, "ledger.csv."),
]


@pytest.mark.parametrize(
    ("key", "old_line", "new_value"),
    _RULE_24_REFUSED,
    ids=[new_value for _, _, new_value in _RULE_24_REFUSED],
)
def test_rule_24_file_names_must_end_with_letter_or_digit(
    tmp_path: Path, key: str, old_line: str, new_value: str
) -> None:
    path = _write_modified(tmp_path, old_line, f'{key} = "{new_value}"')
    error = _expect_error(path, f"output.{key}")
    assert "end with" in str(error)


_RULE_24_ACCEPTED = ["x.csv", "data2", "a"]


@pytest.mark.parametrize("value", _RULE_24_ACCEPTED, ids=_RULE_24_ACCEPTED)
def test_rule_24_names_ending_with_letter_or_digit_are_accepted(tmp_path: Path, value: str) -> None:
    path = _write_modified(tmp_path, _CSV_LINE, f'csv_file_name = "{value}"')
    assert load_site_config(path).output.csv_file_name == value


_REAL_FIRST_PAGE_LINE = 'first_page_url = "https://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"'

_RULE_25_REFUSED = [
    "lsgkerala.gov.in/en/website/web",
    "ftp://lsgkerala.gov.in/en/website/web",
    "file:///C:/pages/web.html",
    "https:///en/website/web",
    "",
]


@pytest.mark.parametrize("url", _RULE_25_REFUSED, ids=_RULE_25_REFUSED)
def test_rule_25_first_page_url_must_be_absolute_http_or_https(tmp_path: Path, url: str) -> None:
    path = _write_modified(tmp_path, _REAL_FIRST_PAGE_LINE, f'first_page_url = "{url}"')
    error = _expect_error(path, "fetch.first_page_url")
    assert "absolute http or https URL" in str(error)


def test_rule_25_plain_http_is_accepted(tmp_path: Path) -> None:
    url = "http://lsgkerala.gov.in/en/website/web?page=%2C%2C%2C0"
    path = _write_modified(tmp_path, _REAL_FIRST_PAGE_LINE, f'first_page_url = "{url}"')
    assert load_site_config(path).fetch.first_page_url == url


def test_rule_26_max_pages_above_the_limit_is_refused(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_pages = 100", f"max_pages = {MAX_PAGES_LIMIT + 1}")
    error = _expect_error(path, "fetch.max_pages")
    assert f"{MAX_PAGES_LIMIT} or less" in str(error)


def test_rule_26_max_pages_at_the_limit_is_accepted(tmp_path: Path) -> None:
    path = _write_modified(tmp_path, "max_pages = 100", f"max_pages = {MAX_PAGES_LIMIT}")
    assert load_site_config(path).fetch.max_pages == MAX_PAGES_LIMIT


def test_rule_26_limit_matches_the_saved_page_names(tmp_path: Path) -> None:
    # Page indexes start at 0, so a run of MAX_PAGES_LIMIT pages saves the
    # last page at index MAX_PAGES_LIMIT - 1, and one more page cannot be saved.
    cache = PageCache(tmp_path, "site", "run")
    cache.save(MAX_PAGES_LIMIT - 1, "<html></html>")
    with pytest.raises(ValueError, match="page_index"):
        cache.save(MAX_PAGES_LIMIT, "<html></html>")


# ---------------------------------------------------------------------------
# find_site_config
# ---------------------------------------------------------------------------


def test_find_site_config_good_id() -> None:
    assert find_site_config("lsgkerala_websites", SITES_DIR) == REAL_SETTINGS


def test_find_site_config_refuses_path_tricks(tmp_path: Path) -> None:
    # Put a real file where "../evil" would point, to prove the id check stops it.
    sites_dir = tmp_path / "sites"
    sites_dir.mkdir()
    shutil.copy(REAL_SETTINGS, tmp_path / "evil.toml")
    with pytest.raises(ConfigError) as caught:
        find_site_config("../evil", sites_dir)
    assert caught.value.key == "site_id"


def test_find_site_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        find_site_config("no_such_site", tmp_path)
    assert caught.value.key == "site_id"
    assert "no_such_site" in str(caught.value)
