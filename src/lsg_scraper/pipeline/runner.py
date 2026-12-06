"""Run a whole scrape for one site, or re-check a saved run, step by step."""

from dataclasses import dataclass
from pathlib import Path

from lsg_scraper.output.ledger import LedgerEntry
from lsg_scraper.pipeline.progress import ProgressReporter
from lsg_scraper.validation.checks import ValidationReport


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


def list_site_ids(sites_dir: Path) -> list[str]:
    """Return the ids of all site settings files in ``sites_dir``, sorted.

    Args:
        sites_dir: The folder holding ``<site id>.toml`` files.

    Returns:
        The site ids, for example ``["lsgkerala_websites"]``.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer B")


def run_site(
    site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
) -> RunResult:
    """Download, parse, check and save one site, reporting progress throughout.

    Steps: load settings; read robots.txt; download every page politely and
    save it under ``cache/``; parse; build, sort and renumber records; run all
    checks; only if every check passes, write the CSV and append the ledger.

    Args:
        site_id: The site to run.
        sites_dir: The folder holding the site settings files.
        project_root: The project folder (``cache/`` and ``output/`` live here).
        reporter: Receives progress updates.

    Returns:
        The outcome. A failed check gives ``succeeded=False`` and writes nothing.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer B")


def recheck_saved_run(
    site_id: str,
    sites_dir: Path,
    project_root: Path,
    run_directory: Path,
    reporter: ProgressReporter,
) -> RunResult:
    """Run the same steps as ``run_site`` on saved pages, without downloading.

    Args:
        site_id: The site the saved run belongs to.
        sites_dir: The folder holding the site settings files.
        project_root: The project folder (``output/`` lives here).
        run_directory: The saved run's folder under ``cache/``.
        reporter: Receives progress updates.

    Returns:
        The outcome, as for ``run_site``.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer B")
