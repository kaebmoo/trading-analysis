"""TC-004g follows the README in an empty SQLite workspace."""

import csv
import re
import shlex
from datetime import UTC, datetime
from io import StringIO
from pathlib import Path
from stat import S_IMODE
from uuid import UUID

import pytest

from trading_analysis.cli import data, registry
from trading_analysis.cli.main import main

ROOT = Path(__file__).resolve().parents[2]
GRANTS = ".private/rights/grants.json"
DIRECTORIES = {".private", ".private/audit", ".private/rights"}
COUNTS = "rows: original=7 valid=7 rejected=0 duplicates=0 inserted=7 updated=0 unchanged=0"

# Read the sample oldest first: Open, High, Low and Price (close). Each later session
# witnesses the previous one after grace. Nothing witnesses the last session.
# For each period take first open, highest high, lowest low and last close.
# Jan 29-Feb 2 supplies five final weekdays. Feb 5-6 supplies two inputs, with
# one partial and five dates outside coverage (Feb 7-11). January lacks Jan 1-28.
# February supplies four inputs, with one partial and 22 dates outside coverage.
BARS = {
    "1D": [
        "2001-01-29,10,12,9,11,true",
        "2001-01-30,11,13,10,12,true",
        "2001-01-31,12,14,11,13,true",
        "2001-02-01,13,15,12,14,true",
        "2001-02-02,14,16,13,15,true",
        "2001-02-05,15,17,14,16,true",
        "2001-02-06,16,18,15,17,false",
    ],
    "1W": ["2001-01-29,10,16,9,15,true,5,0", "2001-02-05,15,18,14,17,false,2,6"],
    "1M": ["2001-01-01,10,14,9,13,false,3,28", "2001-02-01,13,18,12,17,false,4,23"],
}


def _check_bars(timeframe: str, output: str, example: str) -> None:
    fields = ["open", "high", "low", "close", "is_final"]
    daily = timeframe == "1D"
    columns = ["session_date", *fields] if daily else ["period_start", *fields, "inputs", "missing"]
    reader = csv.DictReader(StringIO(output))
    rows = list(reader)
    assert [",".join(row[key] for key in columns) for row in rows] == BARS[timeframe]

    # Compare the complete printed example, including header, column order and blank volume.
    lines = output.splitlines(keepends=True)
    for i, row in enumerate(rows, start=1):
        identifier = row["revision_id" if daily else "aggregate_ref"]
        if daily:
            assert str(UUID(identifier)) == identifier
        else:
            assert re.fullmatch("[0-9a-f]{64}", identifier)
        lines[i] = lines[i].replace(identifier, "<uuid>" if daily else "<sha256>")
    assert "".join(lines) == example


def _command(args: list[str]) -> str:
    name = " ".join(args[:2])
    if name == "data show":
        name += " " + args[args.index("--timeframe") + 1]
    return name


def _run_cli(args: list[str]) -> str:
    if args[:2] == ["data", "import"]:
        path = args.index("--file") + 1
        assert args[path] == "$CHECKOUT/data/samples/synthetic.csv"
        args[path] = args[path].replace("$CHECKOUT", str(ROOT))
    if args[:2] == ["data", "show"]:
        assert args[-2:] == ["|", "cat"]
        args = args[:-2]  # StringIO is non-terminal stdout, as in the pipe.
    out, err = StringIO(), StringIO()
    code = main(args, environ={}, stdout=out, stderr=err)
    assert (code, err.getvalue()) == (0, ""), args
    return out.getvalue()


def test_tc_004g_first_import(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = re.search(r"^## First import\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    assert section, "Missing README section: First import"
    monkeypatch.chdir(tmp_path)

    def clock() -> datetime:
        return datetime(2001, 2, 8, tzinfo=UTC)

    monkeypatch.setattr(data, "system_clock", clock)
    monkeypatch.setattr(registry, "system_clock", clock)
    blocks = re.findall(
        r"^(?:Save as `([^`\n]+)`\.\n)?```(\w+)\n(.*?)^```$", section[1], re.M | re.S
    )
    assert [name for name, kind, _ in blocks if kind == "json"] == [
        "rules.json",
        "capabilities.json",
        GRANTS,
    ], "Missing or out-of-order README JSON file"
    commands = [
        _command(shlex.split(line)[1:])
        for _, kind, body in blocks
        if kind == "sh"
        for line in body.splitlines()
        if line.startswith("trading-analysis ")
    ]
    assert commands == [
        "db migrate",
        "registry profile-add",
        "registry instrument-add",
        "registry instrument-enable",
        "registry series-add",
        "registry list",
        "data import",
        "data show 1D",
        "data show 1W",
        "data show 1M",
    ], "Missing or out-of-order README command"

    examples: list[str] = []
    last_command = output = ""
    for filename, kind, body in blocks:
        if kind == "json":
            if filename == GRANTS:
                assert last_command == "registry list"
                assert S_IMODE(Path(filename).stat().st_mode) == 0o600
                for directory in DIRECTORIES:
                    assert S_IMODE(Path(directory).stat().st_mode) == 0o700
            Path(filename).write_text(body, encoding="utf-8")
        elif kind == "text":
            assert last_command == "data import"
            assert body == COUNTS + "\n" and COUNTS in output.splitlines()
            examples.append("rows")
        elif kind == "csv":
            timeframe = last_command.removeprefix("data show ")
            _check_bars(timeframe, output, body)
            examples.append(timeframe)
        else:
            assert kind == "sh"
            for line in body.splitlines():
                program, *args = shlex.split(line)
                if program == "mkdir":
                    assert args[:2] == ["-m", "700"] and set(args[2:]) == DIRECTORIES
                    for directory in args[2:]:
                        Path(directory).mkdir(mode=0o700)
                elif program == "install":
                    assert args == ["-m", "600", "/dev/null", GRANTS]
                    Path(GRANTS).touch(mode=0o600, exist_ok=False)
                else:
                    assert program == "trading-analysis"
                    last_command = _command(args)
                    output = _run_cli(args)
    assert examples == ["rows", "1D", "1W", "1M"], "Missing README output block"
