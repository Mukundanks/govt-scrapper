"""Basic package tests: version and command-line subcommands."""

import lsg_scraper
from lsg_scraper.cli import build_parser


def test_version() -> None:
    assert lsg_scraper.__version__ == "0.1.0"


def test_parser_knows_run() -> None:
    args = build_parser().parse_args(["run", "lsgkerala_websites"])
    assert args.command == "run"
    assert args.site_id == "lsgkerala_websites"


def test_parser_knows_recheck() -> None:
    args = build_parser().parse_args(["recheck", "lsgkerala_websites", "cache/x/y"])
    assert args.command == "recheck"
    assert args.run_directory == "cache/x/y"


def test_parser_knows_ui_with_default_port() -> None:
    args = build_parser().parse_args(["ui"])
    assert args.command == "ui"
    assert args.port == 5000


def test_parser_ui_port_option() -> None:
    args = build_parser().parse_args(["ui", "--port", "8080"])
    assert args.port == 8080
