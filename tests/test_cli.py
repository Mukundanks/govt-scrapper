"""Tests for the ``run``, ``recheck`` and ``ui`` commands of the command line."""

from pathlib import Path

import pytest

from lsg_scraper import cli
from lsg_scraper.pipeline.progress import ProgressReporter, ProgressSnapshot
from lsg_scraper.pipeline.runner import RunResult


def _result(succeeded: bool) -> RunResult:
    return RunResult(succeeded, "Final message", None, (), None)


def _report(reporter: ProgressReporter, *statuses: str) -> None:
    for status in statuses:
        reporter.report(ProgressSnapshot(status_text=status))


def test_run_prints_each_status_once_and_the_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[tuple[str, Path, Path]] = []

    def fake_run_site(
        site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
    ) -> RunResult:
        calls.append((site_id, sites_dir, project_root))
        _report(reporter, "Reading robots.txt", "Reading robots.txt", "Fetching page 1")
        return _result(succeeded=True)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "run_site", fake_run_site)
    assert cli.main(["run", "lsgkerala_websites"]) == 0
    assert calls == [("lsgkerala_websites", tmp_path / "sites", tmp_path)]
    assert capsys.readouterr().out.splitlines() == [
        "Reading robots.txt",
        "Fetching page 1",
        "Final message",
    ]


def test_failed_run_exits_with_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fake_run_site(
        site_id: str, sites_dir: Path, project_root: Path, reporter: ProgressReporter
    ) -> RunResult:
        return _result(succeeded=False)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "run_site", fake_run_site)
    assert cli.main(["run", "lsgkerala_websites"]) == 1
    assert capsys.readouterr().out.splitlines() == ["Final message"]


@pytest.mark.parametrize(("succeeded", "exit_code"), [(True, 0), (False, 1)])
def test_recheck_passes_the_run_folder(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    succeeded: bool,
    exit_code: int,
) -> None:
    calls: list[tuple[str, Path, Path, Path]] = []

    def fake_recheck(
        site_id: str,
        sites_dir: Path,
        project_root: Path,
        run_directory: Path,
        reporter: ProgressReporter,
    ) -> RunResult:
        calls.append((site_id, sites_dir, project_root, run_directory))
        _report(reporter, "Reading tables")
        return _result(succeeded)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "recheck_saved_run", fake_recheck)
    run_folder = "cache/lsgkerala_websites/2026-12-07T14-30-00"
    assert cli.main(["recheck", "lsgkerala_websites", run_folder]) == exit_code
    assert calls == [("lsgkerala_websites", tmp_path / "sites", tmp_path, Path(run_folder))]
    assert capsys.readouterr().out.splitlines() == ["Reading tables", "Final message"]


def test_ui_serves_from_the_project_folder_on_the_given_port(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[tuple[Path, Path, int]] = []

    def fake_serve(sites_dir: Path, project_root: Path, port: int = 5000) -> None:
        calls.append((sites_dir, project_root, port))

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "serve", fake_serve)
    assert cli.main(["ui", "--port", "5050"]) == 0
    assert cli.main(["ui"]) == 0
    assert calls == [
        (tmp_path / "sites", tmp_path, 5050),
        (tmp_path / "sites", tmp_path, cli.DEFAULT_UI_PORT),
    ]
