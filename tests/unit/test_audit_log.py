"""TC-011b file checks. Permission tests assume a non-root test runner."""

import json
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from errno import ENOSPC
from pathlib import Path
from stat import S_IMODE
from threading import Barrier

import pytest

from tests.unit.test_rights_policy import ACTOR, CORRELATION, NOW, SERIES
from trading_analysis.core.errors import AuditUnavailableError
from trading_analysis.domain.rights import DestinationClass as Dest
from trading_analysis.domain.rights import Operation as Op
from trading_analysis.domain.rights import Outcome, RightsEvent
from trading_analysis.domain.rights import ReasonCode as Reason
from trading_analysis.services.audit_log import JsonlAuditLog

LOG = Path(".private/audit/rights.jsonl")
EVENT = RightsEvent(
    NOW,
    CORRELATION,
    ACTOR,
    SERIES,
    Op.QUERY,
    Dest.LOCAL_SESSION,
    1,
    Outcome.ALLOW,
    Reason.PERMITTED,
)
FIRST = (
    b'{"actor":"synthetic-owner","correlation_id":"0123456789abcdef0123456789abcdef",'
    b'"destination":"local_session","grant_version":1,"occurred_at":"2027-01-01T00:00:00.000000Z",'
    b'"operation":"query","outcome":"ALLOW","reason":"PERMITTED",'
    b'"series_id":"00000000-0000-0000-0000-000000000011"}\n'
)
KEYS: set[str] = set(json.loads(FIRST))
SECOND = (
    b'{"actor":"synthetic-owner","correlation_id":"0123456789abcdef0123456789abcdef",'
    b'"destination":"local_session","grant_version":null,"occurred_at":"2027-01-01T00:00:00.000001Z",'
    b'"operation":"query","outcome":"DENY","reason":"GRANT_MISSING",'
    b'"series_id":"00000000-0000-0000-0000-000000000011"}\n'
)


def file_snapshot(root: Path) -> dict[Path, bytes | str]:
    return {
        path: os.readlink(path) if path.is_symlink() else path.read_bytes()
        for path in root.rglob("*")
        if path.is_symlink() or path.is_file()
    }


def full_disk(_fd: int, _line: bytes) -> int:
    raise OSError(ENOSPC, "injected disk full")


@pytest.mark.parametrize("mask", [0, 0o077])
def test_tc_011b_exact_bytes_and_private_modes(tmp_path: Path, mask: int) -> None:
    sink, path = JsonlAuditLog(tmp_path, LOG), tmp_path / LOG
    previous_mask = os.umask(mask)
    try:
        sink.append(EVENT)
    finally:
        os.umask(previous_mask)
    modes = [S_IMODE(p.stat().st_mode) for p in (path.parent.parent, path.parent, path)]
    assert modes == [0o700, 0o700, 0o600]
    original = path.read_bytes()
    assert original == FIRST
    sink.append(
        replace(
            EVENT,
            occurred_at=NOW.replace(microsecond=1),
            grant_version=None,
            outcome=Outcome.DENY,
            reason=Reason.GRANT_MISSING,
        )
    )
    payload = path.read_bytes()
    assert payload.startswith(original)
    assert payload == FIRST + SECOND
    assert all(json.loads(line).keys() == KEYS for line in payload.splitlines())
    for canary in (os.fsencode(tmp_path), b"grants", b"synthetic-series"):
        assert canary not in payload


def test_tc_011b_nested_directory_and_file_mode_under_restrictive_umask(tmp_path: Path) -> None:
    nested = LOG.parent / "nested" / LOG.name
    sink = JsonlAuditLog(tmp_path, nested)
    sink.append(EVENT)
    directory = (tmp_path / nested).parent
    assert S_IMODE(directory.stat().st_mode) == 0o700
    second = nested.with_name("second.jsonl")
    previous_mask = os.umask(0o777)
    try:
        JsonlAuditLog(tmp_path, second).append(EVENT)
    finally:
        os.umask(previous_mask)
    assert S_IMODE((tmp_path / second).stat().st_mode) == 0o600
    assert (tmp_path / second).read_bytes() == FIRST


@pytest.mark.parametrize(
    "state",
    (
        "disabled symlink dangling private-symlink audit-symlink public-file public-directory "
        "hardlink read-only-file read-only-directory directory full short fsync parent-fsync"
    ).split(),
)
def test_tc_011b_append_failures_preserve_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, state: str
) -> None:
    path, target = tmp_path / LOG, tmp_path / "separate"
    if state == "private-symlink":
        target.mkdir(mode=0o700)
        path.parent.parent.symlink_to(target, target_is_directory=True)
    elif state != "disabled":
        path.parent.parent.mkdir(mode=0o700)
        if state == "audit-symlink":
            target.mkdir(mode=0o700)
            path.parent.symlink_to(target, target_is_directory=True)
        else:
            path.parent.mkdir(mode=0o700)
    if state in {"symlink", "dangling"}:
        if state == "symlink":
            target.write_bytes(b"synthetic target\n")
        path.symlink_to(target)
    if state in {"public-file", "hardlink", "read-only-file"}:
        path.write_bytes(FIRST)
        path.chmod({"public-file": 0o644, "read-only-file": 0o400}.get(state, 0o600))
    if state == "hardlink":
        target.hardlink_to(path)
    if state in {"public-directory", "read-only-directory"}:
        path.parent.chmod(0o755 if state == "public-directory" else 0o500)
    if state == "directory":
        path.mkdir(mode=0o700)
    if state in {"full", "short", "fsync", "parent-fsync"}:
        JsonlAuditLog(tmp_path, LOG).append(EVENT)
    before = file_snapshot(tmp_path)
    if state == "full":
        monkeypatch.setattr(os, "write", full_disk)
    if state == "short":
        real_write = os.write
        monkeypatch.setattr(os, "write", lambda fd, line: real_write(fd, line[:12]))
    if state in {"fsync", "parent-fsync"}:
        real_fsync = os.fsync

        def fail_fsync(fd: int) -> None:
            if state == "fsync" or os.fstat(fd).st_ino == path.parent.stat().st_ino:
                raise OSError(ENOSPC, "injected sync failure", path)
            real_fsync(fd)

        monkeypatch.setattr(os, "fsync", fail_fsync)
    with pytest.raises(AuditUnavailableError, match="^rights audit log unavailable$"):
        JsonlAuditLog(tmp_path, LOG, enabled=state != "disabled").append(EVENT)
    assert file_snapshot(tmp_path) == before
    if state == "disabled":
        assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("invalid_path", ["absolute", "../outside.jsonl", ".private/audit/../x"])
def test_tc_011b_rejects_paths_outside_audit_root(tmp_path: Path, invalid_path: str) -> None:
    path = tmp_path / "absolute.jsonl" if invalid_path == "absolute" else Path(invalid_path)
    with pytest.raises(AuditUnavailableError, match="^rights audit log unavailable$"):
        JsonlAuditLog(tmp_path, path).append(EVENT)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("shared", [True, False], ids=["one-sink", "eight-sinks"])
def test_tc_011b_concurrent_appends(tmp_path: Path, shared: bool) -> None:
    sink = JsonlAuditLog(tmp_path, LOG)
    start = Barrier(8)

    def append_batch(worker: int) -> None:
        writer = sink if shared else JsonlAuditLog(tmp_path, LOG)
        start.wait(timeout=10)
        for index in range(25):
            writer.append(replace(EVENT, correlation_id=f"{worker * 25 + index:032x}"))

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(append_batch, range(8)))
    lines = [json.loads(line) for line in (tmp_path / LOG).read_bytes().splitlines()]
    assert len(lines) == 200
    assert all(line.keys() == KEYS for line in lines)
    assert Counter(line["correlation_id"] for line in lines) == Counter(
        f"{index:032x}" for index in range(200)
    )
