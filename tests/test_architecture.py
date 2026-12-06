"""Import rules between the packages (spec section 10).

Every ``.py`` file under ``src/lsg_scraper`` is read with ``ast`` (not
imported), and each of its imports of another ``lsg_scraper`` part is checked.
A "part" is a sub-package (``config``, ``fetching`` ...) or ``cli``.
"""

import ast
from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parents[1] / "src" / "lsg_scraper"
PACKAGE_NAME = "lsg_scraper"
ROOT_PART = "(root)"  # The top-level lsg_scraper/__init__.py.


@dataclass(frozen=True)
class InternalImport:
    """One import of an lsg_scraper module, found in one file."""

    file: str  # Path relative to src/, for messages.
    importer: str  # The part that holds the file, e.g. "fetching".
    module: str  # The imported module, e.g. "lsg_scraper.config.models".
    imported: str  # The part being imported, e.g. "config".


def _part_of(module: str) -> str:
    """Return the part of a dotted module name, e.g. 'config' or '(root)'."""
    pieces = module.split(".")
    return pieces[1] if len(pieces) > 1 else ROOT_PART


def _module_name(path: Path) -> str:
    """Return the dotted module name of a file under src/lsg_scraper."""
    relative = path.relative_to(PACKAGE_DIR.parent).with_suffix("")
    pieces = list(relative.parts)
    if pieces[-1] == "__init__":
        pieces.pop()
    return ".".join(pieces)


def _resolve_relative(module_name: str, is_package: bool, node: ast.ImportFrom) -> str:
    """Turn ``from .x import y`` into an absolute module name."""
    base = module_name.split(".")
    if not is_package:
        base.pop()  # A module's relative imports start from its package.
    if node.level > 1:
        base = base[: len(base) - (node.level - 1)]
    return ".".join([*base, node.module] if node.module else base)


def _imported_modules(path: Path) -> list[str]:
    """Return every absolute module name imported by one file."""
    module_name = _module_name(path)
    is_package = path.name == "__init__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                base = _resolve_relative(module_name, is_package, node)
            else:
                base = node.module or ""
            if base == PACKAGE_NAME:
                # "from lsg_scraper import config" imports the part "config".
                modules.extend(f"{base}.{alias.name}" for alias in node.names)
            else:
                modules.append(base)
    return modules


def _internal_imports() -> list[InternalImport]:
    """Collect every import of an lsg_scraper module across the package."""
    found: list[InternalImport] = []
    for path in sorted(PACKAGE_DIR.rglob("*.py")):
        importer = _part_of(_module_name(path))
        file = path.relative_to(PACKAGE_DIR.parent).as_posix()
        for module in _imported_modules(path):
            if module == PACKAGE_NAME or module.startswith(PACKAGE_NAME + "."):
                found.append(InternalImport(file, importer, module, _part_of(module)))
    return found


def _violations(importers: set[str], allowed: set[str]) -> list[str]:
    """List imports by ``importers`` of parts outside ``allowed`` (own part is fine)."""
    return [
        f"{item.file} imports {item.module}"
        for item in _internal_imports()
        if item.importer in importers
        and item.imported != item.importer
        and item.imported not in allowed
    ]


def _importers_of(part: str, allowed_importers: set[str]) -> list[str]:
    """List imports of ``part`` made from outside ``allowed_importers``."""
    return [
        f"{item.file} imports {item.module}"
        for item in _internal_imports()
        if item.imported == part
        and item.importer != part
        and item.importer not in allowed_importers
    ]


def test_the_scan_finds_internal_imports() -> None:
    # Guards the other tests: if the scan found nothing, every rule would pass.
    assert _internal_imports(), "no lsg_scraper imports found; is PACKAGE_DIR right?"


def test_config_imports_no_other_lsg_scraper_module() -> None:
    bad = _violations({"config"}, allowed=set())
    assert not bad, "config must not import other lsg_scraper modules:\n" + "\n".join(bad)


def test_only_pipeline_web_and_cli_import_pipeline() -> None:
    bad = _importers_of("pipeline", {"web", "cli"})
    assert not bad, "only pipeline, web and cli may import lsg_scraper.pipeline:\n" + "\n".join(bad)


def test_only_cli_imports_web_and_nothing_imports_cli() -> None:
    bad = _importers_of("web", {"cli"}) + _importers_of("cli", set())
    assert not bad, (
        "only cli may import lsg_scraper.web, and nothing may import lsg_scraper.cli:\n"
        + "\n".join(bad)
    )


def test_web_imports_only_pipeline() -> None:
    bad = _violations({"web"}, allowed={"pipeline"})
    assert not bad, "web may import only lsg_scraper.pipeline:\n" + "\n".join(bad)


def test_fetching_parsing_and_output_import_only_config() -> None:
    bad = _violations({"fetching", "parsing"}, allowed={"config"})
    # output may also import processing, for the Record type.
    bad += _violations({"output"}, allowed={"config", "processing"})
    assert not bad, (
        "fetching and parsing may import only lsg_scraper.config; "
        "output only lsg_scraper.config and lsg_scraper.processing:\n" + "\n".join(bad)
    )


def test_processing_and_validation_import_only_config_parsing_processing() -> None:
    bad = _violations({"processing", "validation"}, allowed={"config", "parsing", "processing"})
    assert not bad, (
        "processing and validation may import only lsg_scraper.config, "
        "lsg_scraper.parsing and lsg_scraper.processing:\n" + "\n".join(bad)
    )
