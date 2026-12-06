"""The error raised when a site settings file cannot be used."""

from pathlib import Path


class ConfigError(Exception):
    """A site settings file is missing, unreadable or has a wrong value.

    The message always names the settings file and the key at fault, so the
    person editing the file knows exactly where to look.

    Attributes:
        source_path: The settings file that has the problem.
        key: The dotted key at fault, for example ``"fetch.max_retries"``.
        problem: A plain-English description of what is wrong.
    """

    def __init__(self, source_path: Path, key: str, problem: str) -> None:
        self.source_path = source_path
        self.key = key
        self.problem = problem
        super().__init__(f"{source_path}: {key}: {problem}")
