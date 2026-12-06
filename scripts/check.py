"""Run every code check in order and print a PASS/FAIL summary.

Usage:
    uv run python scripts/check.py          # check only
    uv run python scripts/check.py --fix    # first fix lint and formatting, then check

Steps: ruff check, ruff format --check, mypy, pytest. Every step runs even if
an earlier one fails, so one run shows every problem. The exit code is 0 only
if all steps pass.
"""

import argparse
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

# Run every tool from the project root, whatever folder the script is started from.
PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Step:
    """One check to run.

    Attributes:
        name: Label shown in the summary.
        module_args: Arguments after ``python -m``, for example ``["mypy"]``.
    """

    name: str
    module_args: tuple[str, ...]


CHECK_STEPS = (
    Step("ruff check", ("ruff", "check")),
    Step("ruff format --check", ("ruff", "format", "--check")),
    Step("mypy", ("mypy",)),
    Step("pytest", ("pytest",)),
)

FIX_STEPS = (
    Step("ruff check --fix", ("ruff", "check", "--fix")),
    Step("ruff format", ("ruff", "format")),
)


def run_step(step: Step) -> bool:
    """Run one step with the current Python interpreter.

    Using ``sys.executable -m <tool>`` makes sure the tools come from the
    same virtual environment as this script.

    Args:
        step: The step to run.

    Returns:
        True if the step's command exited with code 0.
    """
    command = [sys.executable, "-m", *step.module_args]
    print(f"\n=== {step.name} ===", flush=True)
    # A list of arguments (no shell) means nothing in it is interpreted by a shell.
    completed = subprocess.run(command, cwd=PROJECT_ROOT, check=False)
    return completed.returncode == 0


def print_summary(results: Sequence[tuple[str, bool]]) -> None:
    """Print one PASS or FAIL line per step.

    Args:
        results: Pairs of (step name, passed).
    """
    print("\n=== Summary ===")
    for name, passed in results:
        print(f"{'PASS' if passed else 'FAIL'}  {name}")


def parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    """Parse the command line.

    Args:
        argv: Arguments without the program name, or None for ``sys.argv[1:]``.

    Returns:
        The parsed arguments, with a boolean ``fix``.
    """
    parser = argparse.ArgumentParser(description="Run lint, format, type and test checks.")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="run 'ruff check --fix' and 'ruff format' before the checks",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the checks and return the exit code.

    Args:
        argv: Arguments without the program name, or None for ``sys.argv[1:]``.

    Returns:
        0 if every check passed, 1 otherwise.
    """
    args = parse_args(argv)
    if args.fix:
        # Fix steps are not part of the summary; the checks that follow report the result.
        for step in FIX_STEPS:
            run_step(step)
    results = [(step.name, run_step(step)) for step in CHECK_STEPS]
    print_summary(results)
    return 0 if all(passed for _name, passed in results) else 1


if __name__ == "__main__":
    sys.exit(main())
