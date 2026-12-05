import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "path",
    [
        "data/raw",
        "data/raw/example.csv",
        "data/processed/example.parquet",
        "data/exports/example.json",
        "data/loose.csv",
        "reports/example.md",
        ".private/audit/rights.jsonl",
        ".private/notes/example.md",
        "docs/DATA_QUALITY_REPORT.md",
        "docs/reviews/V1_PHASE_0_REVIEW_REPORT.md",
        "local.db",
        "local.db-wal",
        "nested/dir/local.sqlite",
        "local.sqlite-shm",
        "local.sqlite3",
        "local.sqlite3-journal",
        ".env",
        ".env.local",
        ".env.production",
        ".venv/pyvenv.cfg",
        "src/trading_analysis/__pycache__/x.pyc",
        "src/trading_analysis/__pycache__/marker",
        "tests/module.pyc",
        ".pytest_cache/example",
        ".mypy_cache/example",
        ".ruff_cache/example",
        "build/example",
        "dist/example.whl",
        "src/trading_analysis.egg-info/PKG-INFO",
        ".DS_Store",
        "docs/.DS_Store",
    ],
)
def test_tc_004b_private_paths_ignored(path: str) -> None:
    result = subprocess.run(["git", "check-ignore", "-q", "--", path], cwd=ROOT)
    assert result.returncode == 0


@pytest.mark.parametrize(
    "path",
    [
        ".env.example",
        "data/samples/synthetic.csv",
        "tests/fixtures/example.csv",
        "docs/reviews/V1_PHASE_0_REVIEW_REPORT_R1_REDACTED.md",
        *(f"docs/reviews/V1_PHASE_0_REVIEW_REPORT_R{i}.md" for i in range(2, 7)),
        "docs/PHASE_1_BASELINE.md",
        "src/trading_analysis/data/__init__.py",
        "src/trading_analysis/reporting/__init__.py",
        "src/trading_analysis/reports/example.md",
        "uv.lock",
        "pyproject.toml",
    ],
)
def test_tc_004b_public_paths_eligible(path: str) -> None:
    result = subprocess.run(["git", "check-ignore", "-q", "--", path], cwd=ROOT)
    assert result.returncode == 1
    # Tracked files also return 1 by default, even if a new rule would hide a fresh copy.
    rules = subprocess.run(["git", "check-ignore", "-q", "--no-index", "--", path], cwd=ROOT)
    assert rules.returncode == 1


def test_tc_004b_restricted_paths_untracked() -> None:
    result = subprocess.run(
        [
            "git",
            "ls-files",
            "--format=tracked",
            "--",
            "data/raw/",
            "docs/DATA_QUALITY_REPORT.md",
            "docs/reviews/V1_PHASE_0_REVIEW_REPORT.md",
        ],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    assert result.stdout == b""
