"""Save every downloaded page as raw HTML, and read a saved run back."""

import re
from pathlib import Path

# A plain folder name: starts with a letter or digit, then only letters,
# digits, "_", "." and "-". This refuses "", "..", slashes, backslashes,
# drive letters such as "C:" and leading spaces. [A-Za-z0-9] is used instead
# of \w, because \w also accepts letters and digits from other scripts.
_FOLDER_NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")

# The name of a saved page, for example "page_007.html".
_PAGE_FILE_PATTERN = re.compile(r"page_([0-9]{3})\.html")

# Three digits in the file name allow page indexes 0 to 999.
_MAX_PAGE_INDEX = 999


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
            ValueError: If ``site_id`` or ``run_timestamp`` is not a plain folder name.
            FileExistsError: If the run folder already exists.
        """
        _check_folder_name("site_id", site_id)
        _check_folder_name("run_timestamp", run_timestamp)
        self._run_directory = cache_root / site_id / run_timestamp
        # exist_ok=False: a folder that already exists raises FileExistsError,
        # so the pages of two runs are never mixed (O-18).
        self._run_directory.mkdir(parents=True, exist_ok=False)

    @property
    def run_directory(self) -> Path:
        """The folder where this run's pages are saved."""
        return self._run_directory

    def save(self, page_index: int, html: str) -> Path:
        """Save one page as ``page_<nnn>.html`` (for example ``page_007.html``).

        Args:
            page_index: The page's position in the run, starting at 0.
            html: The page's HTML, saved exactly as received.

        Returns:
            The path of the saved file.

        Raises:
            ValueError: If ``page_index`` is not between 0 and 999.
            FileExistsError: If this page was already saved in this run.
        """
        if not 0 <= page_index <= _MAX_PAGE_INDEX:
            raise ValueError(f"page_index must be 0 to {_MAX_PAGE_INDEX}, got {page_index}.")
        path = self._run_directory / f"page_{page_index:03d}.html"
        # Mode "x" refuses to overwrite a file that exists (FileExistsError).
        # newline="" stops Windows from changing "\n" into "\r\n", so the file
        # holds exactly the text received (O-18).
        with path.open("x", encoding="utf-8", newline="") as file:
            file.write(html)
        return path


def load_saved_run(run_directory: Path) -> list[tuple[int, str]]:
    """Read back every ``page_<nnn>.html`` file of a saved run.

    Other files in the folder are ignored.

    Args:
        run_directory: The folder of one saved run.

    Returns:
        Pairs of (page index, HTML), sorted by page index.

    Raises:
        FileNotFoundError: If ``run_directory`` is not a folder.
    """
    if not run_directory.is_dir():
        raise FileNotFoundError(f"No saved run folder at {run_directory}.")
    pages: list[tuple[int, str]] = []
    for path in run_directory.iterdir():
        match = _PAGE_FILE_PATTERN.fullmatch(path.name)
        if match is None:
            continue
        # newline="" reads line endings back unchanged, as they were saved.
        with path.open(encoding="utf-8", newline="") as file:
            pages.append((int(match.group(1)), file.read()))
    return sorted(pages)


def _check_folder_name(field_name: str, value: str) -> None:
    """Refuse a value that is not a plain folder name.

    Args:
        field_name: The name of the value, for the error message.
        value: The folder name to check.

    Raises:
        ValueError: If ``value`` is not a plain folder name.
    """
    if _FOLDER_NAME_PATTERN.fullmatch(value) is None:
        raise ValueError(
            f"{field_name} must be a plain folder name (letters, digits, '_', '.', '-'), "
            f"got {value!r}."
        )
