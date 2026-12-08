"""Command line for lsg-scraper: ``run``, ``recheck`` and ``ui``.

All three commands work from the project folder (the folder the command is
started in): the site settings are read from its ``sites/`` folder, and
``cache/`` and ``output/`` are written there. ``run`` and ``recheck`` print
each new progress status once, then the result, and exit with 0 on success
and 1 on failure. ``ui`` serves the local web UI on 127.0.0.1 until stopped.
"""

import argparse
from collections.abc import Sequence
from pathlib import Path

from lsg_scraper.pipeline.progress import ProgressSnapshot
from lsg_scraper.pipeline.runner import RunResult, recheck_saved_run, run_site
from lsg_scraper.web.app import serve

DEFAULT_UI_PORT = 5000


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser with its three subcommands.

    Returns:
        The parser for ``run <site_id>``, ``recheck <site_id> <run_directory>``
        and ``ui [--port PORT]``.
    """
    parser = argparse.ArgumentParser(
        prog="lsg-scraper",
        description="Politely download HTML tables from public web pages and save them as CSV.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    run_parser = subcommands.add_parser("run", help="download, check and save one site")
    run_parser.add_argument("site_id", help="site id, for example lsgkerala_websites")

    recheck_parser = subcommands.add_parser(
        "recheck", help="re-check a saved run without downloading again"
    )
    recheck_parser.add_argument("site_id", help="site id, for example lsgkerala_websites")
    recheck_parser.add_argument("run_directory", help="folder of a saved run under cache/")

    ui_parser = subcommands.add_parser("ui", help="start the local web UI")
    ui_parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_UI_PORT,
        help=f"local port to listen on (default {DEFAULT_UI_PORT})",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the command line and run the chosen subcommand.

    Args:
        argv: The arguments without the program name. None means ``sys.argv[1:]``.

    Returns:
        The process exit code (0 means success).
    """
    args = build_parser().parse_args(argv)
    if args.command == "run":
        return _handle_run(args)
    if args.command == "recheck":
        return _handle_recheck(args)
    return _handle_ui(args)


def _handle_run(args: argparse.Namespace) -> int:
    """Run one site and print the result.

    Args:
        args: Parsed arguments with ``site_id``.

    Returns:
        0 if the run succeeded, 1 otherwise.
    """
    project_root = Path.cwd()
    result = run_site(args.site_id, project_root / "sites", project_root, _StatusPrinter())
    return _print_result(result)


def _handle_recheck(args: argparse.Namespace) -> int:
    """Re-check a saved run and print the result.

    Args:
        args: Parsed arguments with ``site_id`` and ``run_directory``.

    Returns:
        0 if every check passed, 1 otherwise.
    """
    project_root = Path.cwd()
    result = recheck_saved_run(
        args.site_id,
        project_root / "sites",
        project_root,
        Path(args.run_directory),
        _StatusPrinter(),
    )
    return _print_result(result)


def _handle_ui(args: argparse.Namespace) -> int:
    """Start the local web UI on ``args.port`` and serve it until stopped.

    Like ``run``, it works from the project folder: settings from ``sites/``,
    ``cache/`` and ``output/`` written there.

    Args:
        args: Parsed arguments with ``port``.

    Returns:
        0 when the server stops normally.
    """
    project_root = Path.cwd()
    serve(project_root / "sites", project_root, port=args.port)
    return 0


class _StatusPrinter:
    """Prints each new status text of a run, one line each.

    The run reports many times with the same status text (for example once
    before and once after each page), so a text is printed only when it
    differs from the last one printed.
    """

    def __init__(self) -> None:
        """Start with nothing printed yet."""
        self._last_printed: str | None = None

    def report(self, snapshot: ProgressSnapshot) -> None:
        """Print the snapshot's status text if it is new.

        Args:
            snapshot: The current progress of the run.
        """
        if snapshot.status_text != self._last_printed:
            print(snapshot.status_text)
            self._last_printed = snapshot.status_text


def _print_result(result: RunResult) -> int:
    """Print the run's final message and turn its outcome into an exit code.

    Args:
        result: The outcome of a run or a re-check.

    Returns:
        0 if the run succeeded, 1 otherwise.
    """
    print(result.message)
    return 0 if result.succeeded else 1
