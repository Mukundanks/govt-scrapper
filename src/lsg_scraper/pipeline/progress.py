"""Progress of a run, shared with whoever is watching (the web UI or the command line)."""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol

from lsg_scraper.processing.records import Record


class RunState(StrEnum):
    """The overall state of a run."""

    IDLE = "idle"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


@dataclass(slots=True)
class ProgressSnapshot:
    """Everything the UI shows about a run. Mutable: updated as the run goes.

    Attributes:
        state: The overall state.
        status_text: Current step in plain words, for example "Fetching page 12 of 60".
        pages_done: Pages downloaded so far.
        pages_total: Total pages, once known.
        current_url: The page being downloaded now.
        rows_collected: Data rows collected so far.
        expected_total_rows: Expected total rows, from the settings file.
        prefix_counts_expected: Expected count per code letter.
        prefix_counts_found: Found count per code letter.
        records: The records collected so far, for the data table.
        result_message: Final message on success or failure.
    """

    state: RunState = RunState.IDLE
    status_text: str = "Waiting"
    pages_done: int = 0
    pages_total: int | None = None
    current_url: str | None = None
    rows_collected: int = 0
    expected_total_rows: int | None = None
    prefix_counts_expected: dict[str, int] = field(default_factory=dict)
    prefix_counts_found: dict[str, int] = field(default_factory=dict)
    records: list[Record] = field(default_factory=list)
    result_message: str | None = None


class ProgressReporter(Protocol):
    """Anything that can receive progress updates during a run."""

    def report(self, snapshot: ProgressSnapshot) -> None:
        """Receive the latest progress of the run.

        Args:
            snapshot: The current progress.
        """
        ...
