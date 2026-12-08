"""Load a site settings file (TOML) and check every value before use.

Loading happens in two stages:

1. **Reading**: every key is read with its expected type. A missing key, an
   unknown key or a wrong type stops loading with a ``ConfigError``.
2. **Checking**: rules that involve several keys, for example "the prefix
   counts add up to the expected total", are checked one by one.

Both stages name the settings file and the key at fault in the error.
"""

import re
import string
import tomllib
import urllib.parse
from pathlib import Path, PureWindowsPath
from typing import Any

from lsg_scraper.config.errors import ConfigError
from lsg_scraper.config.models import (
    ColumnKind,
    ColumnSpec,
    FetchSettings,
    OutputSettings,
    SiteConfig,
    SiteInfo,
    TableSettings,
    ValidationSettings,
)

# Patterns below are used with re.fullmatch, so no ^ or $ anchors are needed.
# (fullmatch is safer than match with "$", which also accepts a trailing newline.)
_IDENTIFIER_PATTERN = re.compile(r"[a-z0-9_]+")
_UTC_OFFSET_PATTERN = re.compile(r"[+-][0-9]{2}:[0-9]{2}")
_PREFIX_PATTERN = re.compile(r"[A-Z]")
# A plain file name starts with a letter or digit and has no folder separators or spaces.
_FILE_NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")

# The one placeholder allowed in a column template.
_TEMPLATE_FIELD = "text"

# The URL schemes a page may be downloaded from.
_WEB_SCHEMES = frozenset({"http", "https"})

# The most pages one run may download. Saved page names have three digits
# (page_000.html to page_999.html, lsg_scraper.fetching.page_cache), so a run
# can save at most 1000 pages. config may not import fetching (spec section
# 10), so a test checks that the two limits match.
MAX_PAGES_LIMIT = 1000

# Ledger change types that do not depend on a column. Must equal the values
# of lsg_scraper.output.ledger.ChangeType. config may not import output
# (spec section 10), so a test checks that the two lists match.
RESERVED_CHANGE_TYPES: frozenset[str] = frozenset(
    {"initial_load", "added", "removed", "no_changes"}
)

# Device names that Windows refuses as file names, with or without an
# extension (for example con.csv). Checked on every system, so a settings
# file that works on Linux also works on Windows.
_WINDOWS_RESERVED_NAMES: frozenset[str] = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{digit}" for digit in range(10)}
    | {f"LPT{digit}" for digit in range(10)}
)


# ---------------------------------------------------------------------------
# Stage 1: reading keys with their types
# ---------------------------------------------------------------------------


class _TableReader:
    """Reads typed values from one TOML table and remembers which keys were used.

    After all expected keys are read, ``finish()`` reports any key that was
    not used, which catches typing mistakes such as ``delay_second``.
    """

    def __init__(self, data: dict[str, Any], location: str, source_path: Path) -> None:
        self._data = data
        self._location = location
        self._source_path = source_path
        self._used_keys: set[str] = set()

    def error(self, key: str, problem: str) -> ConfigError:
        """Build a ConfigError for a key of this table.

        Args:
            key: The key at fault, without the table name.
            problem: What is wrong with it.

        Returns:
            The error, ready to be raised.
        """
        return ConfigError(self._source_path, self._full_key(key), problem)

    def string(self, key: str) -> str:
        """Read a required string value."""
        value = self._take(key)
        if not isinstance(value, str):
            raise self._type_error(key, "a string", value)
        return value

    def optional_string(self, key: str) -> str | None:
        """Read a string value that may be left out (returns None then)."""
        if key not in self._data:
            return None
        return self.string(key)

    def integer(self, key: str) -> int:
        """Read a required whole number."""
        value = self._take(key)
        if not _is_integer(value):
            raise self._type_error(key, "a whole number", value)
        return int(value)

    def number(self, key: str) -> float:
        """Read a required number. A whole number such as ``5`` is accepted."""
        value = self._take(key)
        if not _is_number(value):
            raise self._type_error(key, "a number", value)
        return float(value)

    def string_list(self, key: str) -> tuple[str, ...]:
        """Read a required list of strings."""
        items = self._list(key)
        for index, item in enumerate(items):
            if not isinstance(item, str):
                raise self._type_error(f"{key}[{index}]", "a string", item)
        return tuple(items)

    def integer_list(self, key: str) -> tuple[int, ...]:
        """Read a required list of whole numbers."""
        items = self._list(key)
        for index, item in enumerate(items):
            if not _is_integer(item):
                raise self._type_error(f"{key}[{index}]", "a whole number", item)
        return tuple(int(item) for item in items)

    def number_list(self, key: str) -> tuple[float, ...]:
        """Read a required list of numbers."""
        items = self._list(key)
        for index, item in enumerate(items):
            if not _is_number(item):
                raise self._type_error(f"{key}[{index}]", "a number", item)
        return tuple(float(item) for item in items)

    def table(self, key: str) -> "_TableReader":
        """Read a required sub-table and return a reader for it."""
        value = self._take(key)
        if not isinstance(value, dict):
            raise self._type_error(key, "a table", value)
        return _TableReader(value, self._full_key(key), self._source_path)

    def table_list(self, key: str) -> list["_TableReader"]:
        """Read a required array of tables (``[[key]]`` in TOML)."""
        items = self._list(key)
        readers: list[_TableReader] = []
        for index, item in enumerate(items):
            item_key = f"{key}[{index}]"
            if not isinstance(item, dict):
                raise self._type_error(item_key, "a table", item)
            readers.append(_TableReader(item, self._full_key(item_key), self._source_path))
        return readers

    def string_mapping(self) -> tuple[tuple[str, str], ...]:
        """Read every key of this table as a string value, in file order.

        Used for tables whose keys are free names (not a fixed list).
        """
        return tuple((key, self.string(key)) for key in list(self._data))

    def integer_mapping(self) -> tuple[tuple[str, int], ...]:
        """Read every key of this table as a whole number, in file order."""
        return tuple((key, self.integer(key)) for key in list(self._data))

    def finish(self) -> None:
        """Raise ConfigError if the table has a key that was never read.

        Raises:
            ConfigError: If an unknown key is present.
        """
        unknown_keys = sorted(set(self._data) - self._used_keys)
        if unknown_keys:
            raise self.error(unknown_keys[0], "unknown key (check the spelling)")

    def _take(self, key: str) -> Any:
        """Return the raw value of a required key and mark it as used."""
        if key not in self._data:
            raise self.error(key, "missing key")
        self._used_keys.add(key)
        return self._data[key]

    def _list(self, key: str) -> list[Any]:
        """Return the raw value of a required key that must be a list."""
        value = self._take(key)
        if not isinstance(value, list):
            raise self._type_error(key, "a list", value)
        return value

    def _full_key(self, key: str) -> str:
        """Join this table's location and a key, e.g. ``fetch.max_pages``."""
        return f"{self._location}.{key}" if self._location else key

    def _type_error(self, key: str, expected: str, value: object) -> ConfigError:
        """Build a ConfigError for a value of the wrong type."""
        found = type(value).__name__
        return self.error(key, f"must be {expected}, found {found} {value!r}")


def _is_integer(value: object) -> bool:
    """Return True for a whole number. ``True``/``False`` do not count."""
    # bool is a subclass of int in Python, so it must be excluded on purpose.
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: object) -> bool:
    """Return True for a whole or decimal number. ``True``/``False`` do not count."""
    return _is_integer(value) or isinstance(value, float)


def _read_toml(path: Path) -> dict[str, Any]:
    """Parse the TOML file at ``path``.

    Raises:
        ConfigError: If the file cannot be opened or is not valid TOML.
    """
    try:
        # tomllib requires binary mode; it decodes UTF-8 itself.
        with path.open("rb") as settings_file:
            return tomllib.load(settings_file)
    except OSError as error:
        raise ConfigError(path, "(file)", f"cannot read the file: {error}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(path, "(toml syntax)", f"invalid TOML: {error}") from error


def _read_site(reader: _TableReader) -> SiteInfo:
    """Read the ``[site]`` table."""
    site = SiteInfo(id=reader.string("id"), display_name=reader.string("display_name"))
    reader.finish()
    return site


def _read_fetch(reader: _TableReader) -> FetchSettings:
    """Read the ``[fetch]`` table."""
    fetch = FetchSettings(
        first_page_url=reader.string("first_page_url"),
        page_url_template=reader.string("page_url_template"),
        fallback_first_page=reader.integer("fallback_first_page"),
        fallback_last_page=reader.integer("fallback_last_page"),
        next_link_selector=reader.string("next_link_selector"),
        last_link_selector=reader.string("last_link_selector"),
        max_pages=reader.integer("max_pages"),
        user_agent=reader.string("user_agent"),
        delay_seconds=reader.number("delay_seconds"),
        jitter_seconds=reader.number("jitter_seconds"),
        timeout_seconds=reader.number("timeout_seconds"),
        max_retries=reader.integer("max_retries"),
        retry_backoff_seconds=reader.number_list("retry_backoff_seconds"),
        retry_after_cap_seconds=reader.number("retry_after_cap_seconds"),
        retry_status_codes=reader.integer_list("retry_status_codes"),
    )
    reader.finish()
    return fetch


def _read_table(reader: _TableReader) -> TableSettings:
    """Read the ``[table]`` table."""
    table = TableSettings(
        selector=reader.string("selector"),
        expected_headers=reader.string_list("expected_headers"),
        source_serial_header=reader.string("source_serial_header"),
    )
    reader.finish()
    return table


def _read_column(reader: _TableReader) -> ColumnSpec:
    """Read one ``[[columns]]`` entry."""
    name = reader.string("name")
    kind_text = reader.string("kind")
    allowed_kinds = [kind.value for kind in ColumnKind]
    if kind_text not in allowed_kinds:
        raise reader.error("kind", f"must be one of {allowed_kinds}, found {kind_text!r}")
    column = ColumnSpec(
        name=name,
        kind=ColumnKind(kind_text),
        source_header=reader.optional_string("source_header"),
        template=reader.optional_string("template"),
    )
    reader.finish()
    return column


def _read_output(reader: _TableReader) -> OutputSettings:
    """Read the ``[output]`` table, including ``[output.ledger_tracked_columns]``."""
    tracked_reader = reader.table("ledger_tracked_columns")
    output = OutputSettings(
        directory=reader.string("directory"),
        csv_file_name=reader.string("csv_file_name"),
        ledger_file_name=reader.string("ledger_file_name"),
        encoding=reader.string("encoding"),
        sort_by=reader.string("sort_by"),
        ledger_key_column=reader.string("ledger_key_column"),
        ledger_key_header=reader.string("ledger_key_header"),
        timestamp_utc_offset=reader.string("timestamp_utc_offset"),
        ledger_tracked_columns=tracked_reader.string_mapping(),
    )
    reader.finish()
    return output


def _read_validation(reader: _TableReader) -> ValidationSettings:
    """Read the ``[validation]`` table, including its prefix counts."""
    prefix_reader = reader.table("expected_prefix_counts")
    validation = ValidationSettings(
        expected_total_rows=reader.integer("expected_total_rows"),
        code_column=reader.string("code_column"),
        code_pattern=reader.string("code_pattern"),
        unique_columns=reader.string_list("unique_columns"),
        required_non_empty_headers=reader.string_list("required_non_empty_headers"),
        expected_prefix_counts=prefix_reader.integer_mapping(),
    )
    reader.finish()
    return validation


def _read_site_config(path: Path, data: dict[str, Any]) -> SiteConfig:
    """Build a SiteConfig from parsed TOML data (types checked, rules not yet)."""
    root = _TableReader(data, "", path)
    config = SiteConfig(
        source_path=path,
        site=_read_site(root.table("site")),
        fetch=_read_fetch(root.table("fetch")),
        table=_read_table(root.table("table")),
        columns=tuple(_read_column(column) for column in root.table_list("columns")),
        output=_read_output(root.table("output")),
        validation=_read_validation(root.table("validation")),
    )
    root.finish()
    return config


# ---------------------------------------------------------------------------
# Stage 2: checking rules that involve one or more keys
# ---------------------------------------------------------------------------


def _check_site(config: SiteConfig) -> None:
    """Rules 1 and 17: the site id is safe and matches the file name."""
    if not _IDENTIFIER_PATTERN.fullmatch(config.site.id):
        raise ConfigError(
            config.source_path,
            "site.id",
            f"must use only a-z, 0-9 and _, found {config.site.id!r}",
        )
    # Rule 17: the id must equal the file name without ".toml", so that
    # find_site_config("<id>") always finds the file that declares that id.
    if config.site.id != config.source_path.stem:
        raise ConfigError(
            config.source_path,
            "site.id",
            f"must match the file name {config.source_path.stem!r}, found {config.site.id!r}",
        )


def _check_fetch(config: SiteConfig) -> None:
    """Rules 2 to 6, 25 and 26: page range, limits, waits, retries and URLs."""
    fetch = config.fetch
    path = config.source_path

    # Rule 2: a sensible fallback page range.
    if fetch.fallback_first_page < 0:
        raise ConfigError(path, "fetch.fallback_first_page", "must be 0 or more")
    if fetch.fallback_last_page < 0:
        raise ConfigError(path, "fetch.fallback_last_page", "must be 0 or more")
    if fetch.fallback_first_page > fetch.fallback_last_page:
        raise ConfigError(
            path,
            "fetch.fallback_first_page",
            "must not be greater than fetch.fallback_last_page",
        )

    # Rule 3: at least one page.
    if fetch.max_pages < 1:
        raise ConfigError(path, "fetch.max_pages", "must be 1 or more")

    # Rule 26: no more pages than the saved page names allow.
    if fetch.max_pages > MAX_PAGES_LIMIT:
        raise ConfigError(
            path,
            "fetch.max_pages",
            f"must be {MAX_PAGES_LIMIT} or less (saved page names allow at most "
            f"{MAX_PAGES_LIMIT} pages)",
        )

    # Rule 4: waits are never negative; a timeout of 0 would mean "no time at all".
    waits = {
        "delay_seconds": fetch.delay_seconds,
        "jitter_seconds": fetch.jitter_seconds,
        "retry_after_cap_seconds": fetch.retry_after_cap_seconds,
    }
    for key, seconds in waits.items():
        if seconds < 0:
            raise ConfigError(path, f"fetch.{key}", "must be 0 or more")
    if fetch.timeout_seconds <= 0:
        raise ConfigError(path, "fetch.timeout_seconds", "must be more than 0")

    # Rule 5: one backoff wait for every retry.
    if fetch.max_retries < 0:
        raise ConfigError(path, "fetch.max_retries", "must be 0 or more")
    if len(fetch.retry_backoff_seconds) != fetch.max_retries:
        raise ConfigError(
            path,
            "fetch.retry_backoff_seconds",
            f"must have exactly fetch.max_retries ({fetch.max_retries}) values, "
            f"found {len(fetch.retry_backoff_seconds)}",
        )

    # Rule 6: the template must say where the page number goes.
    if "{page_number}" not in fetch.page_url_template:
        raise ConfigError(path, "fetch.page_url_template", "must contain {page_number}")

    # Rule 25: the first page is a web page on a named host.
    parts = urllib.parse.urlsplit(fetch.first_page_url)
    if parts.scheme not in _WEB_SCHEMES or not parts.netloc:
        raise ConfigError(
            path,
            "fetch.first_page_url",
            f"must be an absolute http or https URL, found {fetch.first_page_url!r}",
        )


def _check_table(config: SiteConfig) -> None:
    """Rule 7: header names are unique and include the serial number header."""
    table = config.table
    path = config.source_path
    duplicates = _duplicates(table.expected_headers)
    if duplicates:
        raise ConfigError(path, "table.expected_headers", f"has duplicate names {duplicates}")
    if table.source_serial_header not in table.expected_headers:
        raise ConfigError(
            path,
            "table.source_serial_header",
            f"{table.source_serial_header!r} is not in table.expected_headers",
        )


def _check_columns(config: SiteConfig) -> None:
    """Rules 8 to 10: the output columns are complete and consistent."""
    path = config.source_path
    columns = config.columns

    # Rule 8: at least one column, and no name used twice.
    if not columns:
        raise ConfigError(path, "columns", "must have at least one [[columns]] entry")
    duplicates = _duplicates([column.name for column in columns])
    if duplicates:
        raise ConfigError(path, "columns", f"has duplicate column names {duplicates}")

    # Rule 9: exactly one row number column, which reads nothing from the page.
    row_number_indexes = [
        index for index, column in enumerate(columns) if column.kind is ColumnKind.ROW_NUMBER
    ]
    if len(row_number_indexes) != 1:
        raise ConfigError(
            path,
            "columns",
            f"must have exactly one column of kind 'row_number', found {len(row_number_indexes)}",
        )
    row_index = row_number_indexes[0]
    row_column = columns[row_index]
    if row_column.source_header is not None:
        raise ConfigError(
            path, f"columns[{row_index}].source_header", "must not be set for 'row_number'"
        )
    if row_column.template is not None:
        raise ConfigError(
            path, f"columns[{row_index}].template", "must not be set for 'row_number'"
        )

    # Rule 10: every cell_text column reads a known header through a valid template.
    for index, column in enumerate(columns):
        if column.kind is ColumnKind.CELL_TEXT:
            _check_cell_text_column(config, index, column)


def _check_cell_text_column(config: SiteConfig, index: int, column: ColumnSpec) -> None:
    """Rule 10 for one column: a known source header and a ``{text}`` template."""
    path = config.source_path
    if column.source_header is None:
        raise ConfigError(path, f"columns[{index}].source_header", "missing key")
    if column.source_header not in config.table.expected_headers:
        raise ConfigError(
            path,
            f"columns[{index}].source_header",
            f"{column.source_header!r} is not in table.expected_headers",
        )
    if column.template is None:
        raise ConfigError(path, f"columns[{index}].template", "missing key")
    problem = _template_problem(column.template)
    if problem is not None:
        raise ConfigError(path, f"columns[{index}].template", problem)


def _template_problem(template: str) -> str | None:
    """Return why a column template is invalid, or None if it is fine.

    A valid template uses ``{text}`` at least once and no other replacement
    field, for example ``"https://{text}/"``.
    """
    try:
        # Formatter().parse splits "a{text}b" into (literal, field, spec, conversion) parts.
        parts = list(string.Formatter().parse(template))
    except ValueError as error:
        return f"is not a valid template: {error}"
    field_count = 0
    for _literal, field_name, format_spec, conversion in parts:
        if field_name is None:
            continue  # A plain-text part with no replacement field.
        if field_name != _TEMPLATE_FIELD or format_spec or conversion:
            return f"may only use the replacement field {{{_TEMPLATE_FIELD}}}"
        field_count += 1
    if field_count == 0:
        return f"must use {{{_TEMPLATE_FIELD}}} at least once"
    return None


def _check_column_references(config: SiteConfig) -> None:
    """Rules 11 and 12: names used elsewhere refer to real columns or headers."""
    path = config.source_path
    cell_text_names = {
        column.name for column in config.columns if column.kind is ColumnKind.CELL_TEXT
    }
    all_column_names = {column.name for column in config.columns}

    # Rule 11: these must be cell_text columns (the row number is not real data).
    must_be_cell_text = {
        "output.sort_by": config.output.sort_by,
        "output.ledger_key_column": config.output.ledger_key_column,
        "validation.code_column": config.validation.code_column,
    }
    for column_name, _change_type in config.output.ledger_tracked_columns:
        must_be_cell_text[f"output.ledger_tracked_columns.{column_name}"] = column_name
    for key, name in must_be_cell_text.items():
        if name not in cell_text_names:
            raise ConfigError(path, key, f"{name!r} is not the name of a 'cell_text' column")

    # Rule 12: unique columns are output columns; required headers are source headers.
    for name in config.validation.unique_columns:
        if name not in all_column_names:
            raise ConfigError(path, "validation.unique_columns", f"{name!r} is not a column name")
    for header in config.validation.required_non_empty_headers:
        if header not in config.table.expected_headers:
            raise ConfigError(
                path,
                "validation.required_non_empty_headers",
                f"{header!r} is not in table.expected_headers",
            )


def _check_validation(config: SiteConfig) -> None:
    """Rules 13 and 14: the code pattern compiles and the prefix counts add up."""
    path = config.source_path
    validation = config.validation

    # Rule 13: the code pattern is a valid regular expression.
    try:
        re.compile(validation.code_pattern)
    except re.error as error:
        raise ConfigError(
            path, "validation.code_pattern", f"is not a valid regular expression: {error}"
        ) from error

    # Rule 14: one uppercase letter per prefix, counts not negative, sum = total.
    prefix_key = "validation.expected_prefix_counts"
    if not validation.expected_prefix_counts:
        raise ConfigError(path, prefix_key, "must have at least one prefix")
    for prefix, count in validation.expected_prefix_counts:
        if not _PREFIX_PATTERN.fullmatch(prefix):
            raise ConfigError(
                path, f"{prefix_key}.{prefix}", "key must be exactly one uppercase letter"
            )
        if count < 0:
            raise ConfigError(path, f"{prefix_key}.{prefix}", "must be 0 or more")
    total = sum(count for _prefix, count in validation.expected_prefix_counts)
    if total != validation.expected_total_rows:
        raise ConfigError(
            path,
            prefix_key,
            f"values add up to {total}, but validation.expected_total_rows is "
            f"{validation.expected_total_rows}",
        )


def _check_output(config: SiteConfig) -> None:
    """Rules 15 and 16: the time zone offset and ledger key header are well formed."""
    path = config.source_path
    output = config.output
    if not _UTC_OFFSET_PATTERN.fullmatch(output.timestamp_utc_offset):
        raise ConfigError(
            path,
            "output.timestamp_utc_offset",
            f"must look like +05:30, found {output.timestamp_utc_offset!r}",
        )
    if not _IDENTIFIER_PATTERN.fullmatch(output.ledger_key_header):
        raise ConfigError(
            path,
            "output.ledger_key_header",
            f"must use only a-z, 0-9 and _, found {output.ledger_key_header!r}",
        )


def _check_change_types(config: SiteConfig) -> None:
    """Rules 18 and 20: change types are well formed, not built-in, and not shared."""
    path = config.source_path
    for column_name, change_type in config.output.ledger_tracked_columns:
        key = f"output.ledger_tracked_columns.{column_name}"
        if not _IDENTIFIER_PATTERN.fullmatch(change_type):
            raise ConfigError(
                path, key, f"change type must use only a-z, 0-9 and _, found {change_type!r}"
            )
        # A built-in name would make a column change look like, for example,
        # an "added" line in the ledger.
        if change_type in RESERVED_CHANGE_TYPES:
            raise ConfigError(
                path,
                key,
                f"change type {change_type!r} is a built-in ledger change type; "
                "choose another name",
            )

    # Rule 20: if two columns shared one change type, a ledger line could not
    # tell which of the two columns changed.
    change_types = [change_type for _, change_type in config.output.ledger_tracked_columns]
    duplicates = _duplicates(change_types)
    if duplicates:
        raise ConfigError(
            path,
            "output.ledger_tracked_columns",
            f"each change type may be used by only one column; used more than once: {duplicates}",
        )


def _check_output_paths(config: SiteConfig) -> None:
    """Rules 19 and 21 to 24: a safe relative output folder and safe, different file names."""
    path = config.source_path
    output = config.output

    directory = output.directory
    if directory.strip() == "":
        raise ConfigError(path, "output.directory", "must not be empty")
    # PureWindowsPath understands both / and \ and drive letters, so the
    # check gives the same answer on Windows and Linux.
    directory_path = PureWindowsPath(directory)
    if directory_path.drive or directory_path.root:
        raise ConfigError(
            path,
            "output.directory",
            f"must be a relative path (no drive letter, no leading / or \\), found {directory!r}",
        )
    if ".." in directory_path.parts:
        raise ConfigError(path, "output.directory", f"must not contain '..', found {directory!r}")
    # Rule 23: no folder in the path may be a Windows device name, for example
    # "con" or "data/nul". As in rule 21, Windows looks only at the part before
    # the first dot, and it also ignores spaces at the end of that part.
    for part in directory_path.parts:
        base_name = part.split(".", 1)[0].rstrip(" ")
        if base_name.upper() in _WINDOWS_RESERVED_NAMES:
            raise ConfigError(
                path,
                "output.directory",
                f"{part!r} in {directory!r} is a reserved device name on Windows; "
                "choose another folder name",
            )

    file_names = {
        "output.csv_file_name": output.csv_file_name,
        "output.ledger_file_name": output.ledger_file_name,
    }
    for key, name in file_names.items():
        if not _FILE_NAME_PATTERN.fullmatch(name):
            raise ConfigError(
                path,
                key,
                "must be a plain file name (letters, digits, _, . and -, "
                f"starting with a letter or digit), found {name!r}",
            )
        # Rule 24: Windows drops a dot at the end of a file name, so "x.csv."
        # would be the same file as "x.csv". Rule 19 allows only ASCII
        # characters, so isalnum() here means an ASCII letter or digit.
        if not name[-1].isalnum():
            raise ConfigError(path, key, f"must end with a letter or digit, found {name!r}")
        # Rule 21: Windows looks only at the part before the first dot, so
        # "con.csv" and "con.backup.csv" are refused just like "con".
        base_name = name.split(".", 1)[0]
        if base_name.upper() in _WINDOWS_RESERVED_NAMES:
            raise ConfigError(
                path, key, f"{name!r} is a reserved device name on Windows; choose another name"
            )

    # Rule 22: Windows file names ignore case, so "a.csv" and "A.CSV" would be
    # the same file and one would overwrite the other.
    if output.csv_file_name.lower() == output.ledger_file_name.lower():
        raise ConfigError(
            path,
            "output.ledger_file_name",
            "must differ from output.csv_file_name (compared ignoring case), "
            f"found {output.ledger_file_name!r}",
        )


def _duplicates(names: list[str] | tuple[str, ...]) -> list[str]:
    """Return the names that appear more than once, in first-seen order."""
    seen: set[str] = set()
    repeated: list[str] = []
    for name in names:
        if name in seen and name not in repeated:
            repeated.append(name)
        seen.add(name)
    return repeated


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------


def load_site_config(path: Path) -> SiteConfig:
    """Load and check a site settings file.

    Args:
        path: Path to a ``sites/<site id>.toml`` file.

    Returns:
        The settings, fully type-checked and validated.

    Raises:
        ConfigError: If the file cannot be read, is not valid TOML, has a
            missing, unknown or wrongly typed key, or breaks a rule. The
            message names the file and the key at fault.
    """
    data = _read_toml(path)
    config = _read_site_config(path, data)
    _check_site(config)
    _check_fetch(config)
    _check_table(config)
    _check_columns(config)
    _check_column_references(config)
    _check_validation(config)
    _check_output(config)
    _check_change_types(config)
    _check_output_paths(config)
    return config


def find_site_config(site_id: str, sites_dir: Path) -> Path:
    """Return the path of the settings file for ``site_id``.

    Args:
        site_id: The site identifier, for example ``"lsgkerala_websites"``.
        sites_dir: The folder holding the site settings files.

    Returns:
        ``sites_dir / f"{site_id}.toml"``.

    Raises:
        ConfigError: If ``site_id`` uses characters other than a-z, 0-9 and
            ``_`` (this blocks path tricks such as ``..``), or if the file
            does not exist.
    """
    candidate = sites_dir / f"{site_id}.toml"
    if not _IDENTIFIER_PATTERN.fullmatch(site_id):
        # Do not build a path from an unsafe id; name the folder instead.
        raise ConfigError(sites_dir, "site_id", f"must use only a-z, 0-9 and _, found {site_id!r}")
    if not candidate.is_file():
        raise ConfigError(candidate, "site_id", f"no settings file for site {site_id!r}")
    return candidate
