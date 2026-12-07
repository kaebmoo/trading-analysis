"""TC-007j import summaries on isolated SQLite and PostgreSQL stores."""

import hashlib
from dataclasses import replace
from pathlib import Path
from uuid import UUID

import pytest

from trading_analysis.services.csv_import import CsvImportRequest, CsvImportService
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from . import test_cli_data_import as cli
from .test_cli_data_import import local_import as local_import
from .test_import_receipt import BASE, HEADER, RULES
from .test_registry_resolver import FEED

SAMPLE = Path(__file__).resolve().parents[2] / "data/samples/synthetic.csv"


def _weekday_series(store: cli.ImportCli, end: str) -> UUID:
    rules = RULES | {"coverage": {"start": "2001-01-29", "end": end}}
    profile = ProfileService(store.engine, clock=store.clock).register_profile(
        "sample-weekdays", "1", "UTC", rules, 3600, "VERIFIED"
    )
    return (
        RegistryService(store.engine)
        .register_series("SYNTH", profile.id, replace(FEED, provider="sample"), "synthetic")
        .id
    )


def test_tc_007j_shipped_sample(local_import: cli.ImportCli) -> None:
    assert SAMPLE.read_bytes() == (
        b"Date,Price,Open,High,Low,Vol.,Change %\n"
        b"02/06/2001,17,16,18,15,,\n"
        b"02/05/2001,16,15,17,14,,\n"
        b"02/02/2001,15,14,16,13,,\n"
        b"02/01/2001,14,13,15,12,,\n"
        b"01/31/2001,13,12,14,11,,\n"
        b"01/30/2001,12,11,13,10,,\n"
        b"01/29/2001,11,10,12,9,,\n"
    )
    series_id = _weekday_series(local_import, "2001-02-06")
    code, out, err = local_import.run(SAMPLE, "--series-id", str(series_id))
    assert (code, err) == (0, "")
    assert "rows: original=7 valid=7 rejected=0 duplicates=0 inserted=7 updated=0 unchanged=0" in (
        out.splitlines()
    )
    assert "warning:" not in out and "LATE_SESSION" not in out
    assert len(local_import.snapshot()[3]) == 7


@pytest.mark.parametrize("preview", [False, True], ids=["commit", "preview"])
def test_tc_007j_zero_valid(local_import: cli.ImportCli, tmp_path: Path, preview: bool) -> None:
    path = tmp_path / "dates.csv"
    path.write_bytes(HEADER + b"2024-03-05" + BASE + b"2024-03-04" + BASE)
    before = local_import.snapshot()
    code, out, err = local_import.run(path, *(("--preview",) if preview else ()))
    assert (code, err) == (0, "")
    lines = out.splitlines()
    assert "rows: original=2 valid=0 rejected=2 duplicates=0 inserted=0 updated=0 unchanged=0" in (
        lines
    )
    assert lines[lines.index("range: none") + 1] == "warning: no valid rows"
    assert lines.count("warning: no valid rows") == 1
    after = local_import.snapshot()
    generations, receipts, _, bars, _ = after
    assert not bars
    if preview:
        assert after == before
    else:
        assert len(receipts) == 1
        assert generations[local_import.series_id] == before[0][local_import.series_id] + 1


def test_tc_007j_mixed_rows(local_import: cli.ImportCli, tmp_path: Path) -> None:
    path = tmp_path / "mixed.csv"
    path.write_bytes(HEADER + b"03/11/2024" + BASE + b"2024-03-04" + BASE)
    code, out, err = local_import.run(path)
    assert (code, err) == (0, "")
    assert "original=2 valid=1 rejected=1" in out and "warning:" not in out


def test_tc_007j_rejected_file(local_import: cli.ImportCli, tmp_path: Path) -> None:
    path = tmp_path / "missing-column.csv"
    payload = b"Date,Open\n03/11/2024,10\n"
    path.write_bytes(payload)
    result = local_import.run(path)
    (receipt,) = local_import.snapshot()[1]
    assert result == (
        2,
        f"data import: REJECTED generation 1\nreceipt: {receipt['id']}\n"
        f"source: {path.name} sha256 {hashlib.sha256(payload).hexdigest()}\n"
        "rows: original=0 valid=0 rejected=0 duplicates=0 inserted=0 updated=0 unchanged=0\n"
        "range: none\nissue: FILE MISSING_COLUMN ERROR REJECT\n",
        "error: INVALID_INPUT: MISSING_COLUMN\n",
    )


@pytest.mark.parametrize(
    ("end", "total"), [("2001-02-07", 5), ("2001-02-08", 6), ("2001-02-28", 20)]
)
def test_tc_007j_late_session_cap(
    local_import: cli.ImportCli, tmp_path: Path, end: str, total: int
) -> None:
    series_id = _weekday_series(local_import, end)
    path = tmp_path / "two-rows.csv"
    payload = HEADER + b"01/31/2001" + BASE + b"01/29/2001,10,10,10,10,\n"
    path.write_bytes(payload)
    service = CsvImportService(
        local_import.engine, clock=local_import.clock, max_bytes=4096, max_rows=8
    )
    preview = service.preview(
        CsvImportRequest(series_id, payload, path.name, "owner", 7, allow_zero_range=True)
    )
    code, out, err = local_import.run(path, "--series-id", str(series_id), "--allow-zero-range")
    assert (code, err) == (0, "")
    expected = [
        "issue: 2001-01-30 MISSING_SESSION WARNING ACCEPT",
        *(
            f"issue: 2001-02-{day} LATE_SESSION WARNING ACCEPT"
            for day in ("01", "02", "05", "06", "07")
        ),
    ]
    if total > 5:
        expected.append(f"issue: LATE_SESSION total={total} first=2001-02-01 last={end} shown=5")
    expected.append("issue: 3 ZERO_RANGE WARNING ACCEPT")
    assert [line for line in out.splitlines() if line.startswith("issue:")] == expected

    _, receipts, issues, _, _ = local_import.snapshot()
    (receipt,) = receipts
    stored = [(row["location"], row["rule"]) for row in issues if row["import_id"] == receipt["id"]]
    assert len(stored) == len(preview.issues) == total + 2
    assert sorted(stored) == sorted((issue.location, issue.rule) for issue in preview.issues)
