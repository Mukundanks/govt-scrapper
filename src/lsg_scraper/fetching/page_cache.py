"""Save every downloaded page as raw HTML, and read a saved run back."""

from pathlib import Path


class PageCache:
    """Saves the raw HTML of one run under ``cache/<site id>/<run timestamp>/``.

    The saved pages are used for troubleshooting and to re-check a run without
    downloading again (spec section 6). Git ignores the ``cache/`` folder.
    """

    def __init__(self, cache_root: Path, site_id: str, run_timestamp: str) -> None:
        """Prepare the folder for one run.

        Args:
            cache_root: The ``cache/`` folder.
            site_id: The site identifier.
            run_timestamp: The run's timestamp, safe for use as a folder name.

        Raises:
            NotImplementedError: Until Sprint 1.
        """
        raise NotImplementedError("Sprint 1: Engineer A")

    @property
    def run_directory(self) -> Path:
        """The folder where this run's pages are saved.

        Raises:
            NotImplementedError: Until Sprint 1.
        """
        raise NotImplementedError("Sprint 1: Engineer A")

    def save(self, page_index: int, html: str) -> Path:
        """Save one page as ``page_<nnn>.html`` (for example ``page_007.html``).

        Args:
            page_index: The page's position in the run, starting at 0.
            html: The page's HTML, saved exactly as received.

        Returns:
            The path of the saved file.

        Raises:
            NotImplementedError: Until Sprint 1.
        """
        raise NotImplementedError("Sprint 1: Engineer A")


def load_saved_run(run_directory: Path) -> list[tuple[int, str]]:
    """Read back every ``page_<nnn>.html`` file of a saved run.

    Args:
        run_directory: The folder of one saved run.

    Returns:
        Pairs of (page index, HTML), sorted by page index.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer A")
