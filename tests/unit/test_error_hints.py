"""TC-011d fixed diagnostics and audit permission checks on a non-root runner."""

from io import StringIO
from pathlib import Path
from stat import S_IMODE
from unittest.mock import Mock

import pytest

from tests.unit.test_audit_log import EVENT, LOG
from trading_analysis.cli.main import main
from trading_analysis.core.errors import AuditPathNotPrivateError, AuditUnavailableError
from trading_analysis.domain.registry import InactiveInstrumentError, UnknownSymbolError
from trading_analysis.services.audit_log import JsonlAuditLog


def test_tc_011d_fixed_hints() -> None:
    assert UnknownSymbolError().hint == (
        'register the instrument and a series with "trading-analysis registry", then retry'
    )
    assert InactiveInstrumentError().hint == (
        'enable the instrument with "trading-analysis registry instrument-enable", then retry'
    )
    assert AuditPathNotPrivateError().hint == (
        "make the audit directories owner-only (chmod 700) and the audit log owner-only "
        "(chmod 600), then retry"
    )


@pytest.mark.parametrize(
    ("error", "exit_code", "diagnostic"),
    [
        (AuditUnavailableError(), 4, "error: AUDIT_UNAVAILABLE: rights audit log unavailable\n"),
        (RuntimeError("private detail"), 1, "error: INTERNAL_ERROR: unexpected failure\n"),
    ],
)
def test_tc_011d_unhinted_stderr(
    monkeypatch: pytest.MonkeyPatch, error: Exception, exit_code: int, diagnostic: str
) -> None:
    monkeypatch.setattr("trading_analysis.cli.main.migrate_database", Mock(side_effect=error))
    out, err = StringIO(), StringIO()
    assert main(["db", "migrate"], environ={}, stdout=out, stderr=err) == exit_code
    assert (out.getvalue(), err.getvalue()) == ("", diagnostic)


@pytest.mark.parametrize(
    ("relative_path", "mode"),
    [(LOG.parent, 0o750), (LOG.parent, 0o755), (LOG, 0o640), (LOG, 0o644)],
)
def test_tc_011d_non_private_audit_path(tmp_path: Path, relative_path: Path, mode: int) -> None:
    sink = JsonlAuditLog(tmp_path, LOG)
    sink.append(EVENT)
    path = tmp_path / relative_path
    path.chmod(mode)
    with pytest.raises(AuditPathNotPrivateError, match="^rights audit log unavailable$"):
        sink.append(EVENT)
    assert S_IMODE(path.stat().st_mode) == mode


@pytest.mark.parametrize("fault", ["wrong-type", "symlink", "disabled", "hardlink"])
def test_tc_011d_other_audit_failures(tmp_path: Path, fault: str) -> None:
    path = tmp_path / LOG
    path.parent.parent.mkdir(mode=0o700)
    if fault == "wrong-type":
        path.parent.touch()
    elif fault == "symlink":
        target = tmp_path / "target"
        target.mkdir()
        path.parent.symlink_to(target, target_is_directory=True)
    elif fault == "hardlink":
        path.parent.mkdir(mode=0o700)
        path.touch()
        path.chmod(0o644)
        (tmp_path / "second-link").hardlink_to(path)

    with pytest.raises(AuditUnavailableError, match="^rights audit log unavailable$") as caught:
        JsonlAuditLog(tmp_path, LOG, enabled=fault != "disabled").append(EVENT)
    assert type(caught.value) is AuditUnavailableError
    assert caught.value.hint is None
