"""Typed, read-only settings for one site, one dataclass per TOML table.

The loader (``loader.py``) builds these from a ``sites/<site id>.toml`` file.
Every class is frozen, so settings cannot change by accident during a run.
Lists from the file become tuples for the same reason.
"""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SiteInfo:
    """The ``[site]`` table: who this settings file is for.

    Attributes:
        id: Short identifier, lowercase letters, digits and ``_`` only.
        display_name: Human-friendly name shown in the UI.
    """

    id: str
    display_name: str


@dataclass(frozen=True, slots=True)
class FetchSettings:
    """The ``[fetch]`` table: which pages to download and how politely.

    Attributes:
        first_page_url: URL of the first page of the table.
        page_url_template: Page URL with a ``{page_number}`` placeholder,
            used only when the Next link is missing.
        fallback_first_page: First page number for the fallback range.
        fallback_last_page: Last page number for the fallback range.
        next_link_selector: CSS selector for the pager's Next link.
        last_link_selector: CSS selector for the pager's Last link.
        max_pages: Safety maximum of pages to follow in one run.
        user_agent: The User-Agent header sent with every request.
        delay_seconds: Fixed wait between two requests.
        jitter_seconds: Extra random wait (0 up to this value) between requests.
        timeout_seconds: Time limit for one request.
        max_retries: How many times a failed request is tried again.
        retry_backoff_seconds: Wait before each retry, one value per retry.
        retry_after_cap_seconds: Upper limit for a server's ``Retry-After``.
        retry_status_codes: HTTP status codes that are worth retrying.
    """

    first_page_url: str
    page_url_template: str
    fallback_first_page: int
    fallback_last_page: int
    next_link_selector: str
    last_link_selector: str
    max_pages: int
    user_agent: str
    delay_seconds: float
    jitter_seconds: float
    timeout_seconds: float
    max_retries: int
    retry_backoff_seconds: tuple[float, ...]
    retry_after_cap_seconds: float
    retry_status_codes: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class TableSettings:
    """The ``[table]`` table: how to find the data table on a page.

    Attributes:
        selector: CSS selector that matches exactly the data table.
        expected_headers: The header names the table must have, in order.
        source_serial_header: The site's own serial number column.
    """

    selector: str
    expected_headers: tuple[str, ...]
    source_serial_header: str


class ColumnKind(StrEnum):
    """How the value of an output column is produced."""

    # Renumbered 1..N after sorting.
    ROW_NUMBER = "row_number"
    # Text of a source cell, placed into a template at ``{text}``.
    CELL_TEXT = "cell_text"


@dataclass(frozen=True, slots=True)
class ColumnSpec:
    """One ``[[columns]]`` entry: one column of the output CSV.

    Attributes:
        name: Column name in the output CSV.
        kind: How the value is produced.
        source_header: Source table header to read (``cell_text`` only).
        template: Format string with ``{text}`` (``cell_text`` only).
    """

    name: str
    kind: ColumnKind
    source_header: str | None
    template: str | None


@dataclass(frozen=True, slots=True)
class OutputSettings:
    """The ``[output]`` table: where and how results are written.

    Attributes:
        directory: Output folder, relative to the project root.
        csv_file_name: File name of the main CSV.
        ledger_file_name: File name of the update ledger CSV.
        encoding: Text encoding of both files (``utf-8-sig`` adds a BOM).
        sort_by: Output column the rows are sorted by.
        ledger_key_column: Output column used to match rows between runs.
        ledger_key_header: Ledger CSV header for that key column.
        timestamp_utc_offset: Time zone of ledger timestamps, e.g. ``+05:30``.
        ledger_tracked_columns: Pairs of (output column, change type),
            in file order.
    """

    directory: str
    csv_file_name: str
    ledger_file_name: str
    encoding: str
    sort_by: str
    ledger_key_column: str
    ledger_key_header: str
    timestamp_utc_offset: str
    ledger_tracked_columns: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class ValidationSettings:
    """The ``[validation]`` table: the hard checks before anything is written.

    Attributes:
        expected_total_rows: Exact number of data rows expected.
        code_column: Output column holding the code checked below.
        code_pattern: Regular expression every code must match fully.
        unique_columns: Output columns whose values must all be different.
        required_non_empty_headers: Source headers whose cells must not be empty.
        expected_prefix_counts: Pairs of (first letter of code, expected count),
            in file order.
    """

    expected_total_rows: int
    code_column: str
    code_pattern: str
    unique_columns: tuple[str, ...]
    required_non_empty_headers: tuple[str, ...]
    expected_prefix_counts: tuple[tuple[str, int], ...]


@dataclass(frozen=True, slots=True)
class SiteConfig:
    """All settings for one site, as loaded from its settings file.

    Attributes:
        source_path: The settings file these values came from.
        site: The ``[site]`` table.
        fetch: The ``[fetch]`` table.
        table: The ``[table]`` table.
        columns: The ``[[columns]]`` entries, in output order.
        output: The ``[output]`` table.
        validation: The ``[validation]`` table.
    """

    source_path: Path
    site: SiteInfo
    fetch: FetchSettings
    table: TableSettings
    columns: tuple[ColumnSpec, ...]
    output: OutputSettings
    validation: ValidationSettings
