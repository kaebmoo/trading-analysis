"""TC-011d through the import CLI on each isolated backend."""

from pathlib import Path

import pytest

from trading_analysis.core.errors import AUDIT_PATH_NOT_PRIVATE_HINT
from trading_analysis.domain.registry import INACTIVE_INSTRUMENT_HINT, UNKNOWN_SYMBOL_HINT
from trading_analysis.services.registry import RegistryService

from . import test_cli_data_import as cli
from .test_cli_data_import import local_import as local_import

ACTOR = "synthetic-operator"
GRANT_VERSION = 813


@pytest.fixture
def granted_import(local_import: cli.ImportCli) -> cli.ImportCli:
    cli._grant(actor=ACTOR, grant_version=GRANT_VERSION, access_record_required=True)
    return local_import


def _assert_hint(stderr: str, first_line: str, hint: str, tmp_path: Path, symbol: str) -> None:
    assert stderr == f"{first_line}\nhint: {hint}\n"
    hint_line = stderr.splitlines()[1]
    for value in (str(tmp_path), symbol, ACTOR, str(GRANT_VERSION), "synthetic"):
        assert value not in hint_line


@pytest.mark.parametrize(
    ("symbol", "first_line", "hint"),
    [
        (
            "UNREGISTERED",
            "error: UNKNOWN_SYMBOL: No instrument matches the requested identifier",
            UNKNOWN_SYMBOL_HINT,
        ),
        (
            cli.SYMBOL,
            "error: INACTIVE_INSTRUMENT: The requested instrument is disabled",
            INACTIVE_INSTRUMENT_HINT,
        ),
    ],
)
def test_tc_011d_registry_error(
    granted_import: cli.ImportCli, tmp_path: Path, symbol: str, first_line: str, hint: str
) -> None:
    if symbol == cli.SYMBOL:
        RegistryService(granted_import.engine).set_instrument_enabled("SYNTH", False)
    code, out, err = granted_import.run(cli.FIXTURE, "--actor", ACTOR, symbol=symbol)
    assert (code, out) == (2, "")
    _assert_hint(err, first_line, hint, tmp_path, symbol)


@pytest.mark.parametrize("mode", [0o755, 0o750])
def test_tc_011d_audit_directory_blocks_commit_until_private(
    granted_import: cli.ImportCli, tmp_path: Path, mode: int
) -> None:
    directory = cli.LOG.parent
    directory.mkdir(mode=0o700)
    directory.chmod(mode)
    args = (*cli.OPTIONS, "--actor", ACTOR)
    code, out, err = granted_import.run(cli.FIXTURE, *args)
    assert (code, out) == (4, "")
    _assert_hint(
        err,
        "error: AUDIT_UNAVAILABLE: rights audit log unavailable",
        AUDIT_PATH_NOT_PRIVATE_HINT,
        tmp_path,
        cli.SYMBOL,
    )
    assert granted_import.snapshot() == ({granted_import.series_id: 0}, [], [], [], [])

    directory.chmod(0o700)
    code, out, err = granted_import.run(cli.FIXTURE, *args)
    assert (code, err) == (0, "")
    assert out.startswith("data import: WITH_ISSUES generation 1\n")
