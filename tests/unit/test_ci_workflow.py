"""TC-004d acceptance tests for CI configuration and local checks."""

import json
import os
import re
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parents[2]


def test_tc_004d_workflow_runs_checks_on_both_versions() -> None:
    workflow = ROOT / ".github/workflows/ci.yml"
    assert workflow.is_file()
    contents = workflow.read_text(encoding="utf-8")
    assert 'python-version: ["3.12", "3.13.9"]' in contents
    assert "runs-on: ubuntu-24.04" in contents
    assert "uv sync --frozen" in contents
    assert "make ci" in contents
    assert re.search(r"^permissions:\s*\n +contents: read$", contents, re.MULTILINE)
    assert "image: postgres:16" in contents
    assert "TRADING_ANALYSIS_TEST_POSTGRES_URL: postgresql+psycopg://" in contents
    assert "secrets." not in contents
    assert "pull_request_target" not in contents


def test_tc_004d_make_targets_include_required_checks() -> None:
    contents = (ROOT / "Makefile").read_text(encoding="utf-8")
    for target, required in {
        "ci": {"check", "audit"},
        "check": {"lint", "typecheck", "test", "secret-scan"},
    }.items():
        match = re.search(rf"^{target}:([^\n]*)$", contents, re.MULTILINE)
        assert match is not None
        assert required <= set(match[1].split())


def test_tc_004d_negative_control_is_executable_and_cleans_up() -> None:
    script = ROOT / "scripts/ci_negative_control.sh"
    assert script.is_file()
    assert os.access(script, os.X_OK)
    assert re.search(r"^trap .* EXIT$", script.read_text(encoding="utf-8"), re.MULTILINE)


def test_tc_004d_make_ci_runs_migration_check() -> None:
    contents = (ROOT / "Makefile").read_text(encoding="utf-8")
    match = re.search(r"^ci:([^\n]*)$", contents, re.MULTILINE)
    assert match is not None and "migration-check" in match[1].split()
    assert re.search(
        r'^migration-check:\n\t\.venv/bin/python -m pytest -q -k "tc_006"$',
        contents,
        re.MULTILINE,
    )


def test_tc_004d_secret_baseline_uses_only_relative_eligible_paths() -> None:
    baseline = json.loads((ROOT / ".secrets.baseline").read_text(encoding="utf-8"))
    for filename, findings in baseline["results"].items():
        path = PurePosixPath(filename)
        windows_path = PureWindowsPath(filename)
        assert not path.is_absolute()
        assert not windows_path.anchor
        assert ".." not in path.parts
        assert path != PurePosixPath("uv.lock")
        assert not path.is_relative_to("data/raw")
        assert all(finding["filename"] == filename for finding in findings)
