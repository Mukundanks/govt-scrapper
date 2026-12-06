"""Command line for lsg-scraper: ``run``, ``recheck`` and ``ui``."""

import argparse
from collections.abc import Sequence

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

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer B")


def _handle_recheck(args: argparse.Namespace) -> int:
    """Re-check a saved run and print the result.

    Args:
        args: Parsed arguments with ``site_id`` and ``run_directory``.

    Returns:
        0 if every check passed, 1 otherwise.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer B")


def _handle_ui(args: argparse.Namespace) -> int:
    """Start the local web UI on ``args.port``.

    Args:
        args: Parsed arguments with ``port``.

    Returns:
        0 when the server stops normally.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer B")
