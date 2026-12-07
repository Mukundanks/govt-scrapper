"""Types shared by the steps of a run: the pages handed over, and the result.

The download step (``download.py``) gives a list of ``RunPage``. The check
step (``finish.py``) reads them and gives a ``RunResult``. ``runner.py`` joins
the two steps. Keeping these types in their own module lets each step be
written and tested on its own.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from lsg_scraper.output.ledger import LedgerEntry
from lsg_scraper.validation.checks import ValidationReport


class TextGetter(Protocol):
    """Anything that downloads a URL and returns its text.

    ``PoliteHttpClient`` is one. Tests use a fake that never touches the network.
    """

    def get_text(self, url: str) -> str:
        """Download ``url`` and return the body as text.

        Args:
            url: The absolute URL to download.

        Returns:
            The response body as text.
        """
        ...


@dataclass(frozen=True, slots=True)
class RunPage:
    """One page of a run, downloaded now or read back from a saved run.

    Attributes:
        number: The page's position in the run, counted from 1.
        url: The URL the page came from, or "" when re-checking a saved run.
        saved_path: The saved HTML file of this page.
        html: The page's HTML.
    """

    number: int
    url: str
    saved_path: Path
    html: str


@dataclass(frozen=True, slots=True)
class RunResult:
    """The outcome of one run.

    Attributes:
        succeeded: True if every check passed and the files were written.
        message: Plain-English summary for the user.
        csv_path: The CSV written, or None if nothing was written.
        ledger_entries: The ledger lines appended (empty on failure).
        validation: The check results, or None if the run failed before checking.
    """

    succeeded: bool
    message: str
    csv_path: Path | None
    ledger_entries: tuple[LedgerEntry, ...]
    validation: ValidationReport | None
