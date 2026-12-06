"""Append rights decisions to the project-local private JSON Lines log."""

import fcntl
import json
import os
from contextlib import ExitStack, suppress
from pathlib import Path
from stat import S_IMODE, S_ISDIR, S_ISREG

from trading_analysis.core.errors import AuditPathNotPrivateError, AuditUnavailableError
from trading_analysis.domain.rights import RightsEvent
from trading_analysis.services.rights import DecisionSink

_AUDIT_ROOT = Path(".private/audit")
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_FILE_FLAGS = os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK


class JsonlAuditLog(DecisionSink):
    def __init__(self, root: Path, relative_path: Path, *, enabled: bool = True) -> None:
        self._root = root
        self._path = relative_path
        self._enabled = enabled

    def append(self, event: RightsEvent) -> None:
        """Append one durable event or raise a sanitized AuditUnavailableError."""
        if not self._enabled:
            raise AuditUnavailableError()
        try:
            path = self._path
            if path == _AUDIT_ROOT or not path.is_relative_to(_AUDIT_ROOT) or ".." in path.parts:
                raise AuditUnavailableError()
            line = _encode(event)
            with ExitStack() as stack:
                root = os.open(self._root, _DIRECTORY_FLAGS)
                stack.callback(os.close, root)
                directories = [root]
                for component in path.parts[:-1]:
                    directories.append(_open_private_directory(directories[-1], component, stack))
                fd = _open_private_file(directories[-1], path.name, stack)
                fcntl.flock(fd, fcntl.LOCK_EX)
                _write_line(fd, line, directories)
        except AuditUnavailableError:
            raise
        except Exception:
            raise AuditUnavailableError() from None


def _open_private_directory(parent: int, name: str, stack: ExitStack) -> int:
    try:
        os.mkdir(name, 0o700, dir_fd=parent)
    except FileExistsError:
        created = False
    else:
        created = True
    fd = os.open(name, _DIRECTORY_FLAGS, dir_fd=parent)
    stack.callback(os.close, fd)
    info = os.fstat(fd)
    if not S_ISDIR(info.st_mode) or info.st_uid != os.geteuid():
        raise AuditUnavailableError()
    if info.st_mode & 0o077:
        raise AuditPathNotPrivateError()
    if created and S_IMODE(info.st_mode) != 0o700:
        os.fchmod(fd, 0o700)
    return fd


def _open_private_file(parent: int, name: str, stack: ExitStack) -> int:
    try:
        fd = os.open(name, _FILE_FLAGS | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=parent)
    except FileExistsError:
        fd = os.open(name, _FILE_FLAGS, dir_fd=parent)
        created = False
    else:
        created = True
    stack.callback(os.close, fd)
    info = os.fstat(fd)
    if not S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_nlink != 1:
        raise AuditUnavailableError()
    if info.st_mode & 0o077:
        raise AuditPathNotPrivateError()
    if created and S_IMODE(info.st_mode) != 0o600:
        os.fchmod(fd, 0o600)
    return fd


def _write_line(fd: int, line: bytes, directories: list[int]) -> None:
    previous_size = os.fstat(fd).st_size
    try:
        if os.write(fd, line) != len(line):
            raise AuditUnavailableError()
        os.fsync(fd)
        # A concurrent opener can write first, so sync all directory entries before success.
        for directory in reversed(directories):
            os.fsync(directory)
    except (OSError, AuditUnavailableError):
        # Roll back only this unacknowledged tail while the exclusive lock is held.
        with suppress(OSError):
            if os.fstat(fd).st_size != previous_size:
                os.ftruncate(fd, previous_size)
                os.fsync(fd)
        raise


def _encode(event: RightsEvent) -> bytes:
    fields = {
        "occurred_at": event.occurred_at.isoformat(timespec="microseconds").removesuffix("+00:00")
        + "Z",
        "correlation_id": event.correlation_id,
        "actor": event.actor,
        "series_id": str(event.series_id),
        "operation": event.operation,
        "destination": event.destination,
        "grant_version": event.grant_version,
        "outcome": event.outcome,
        "reason": event.reason,
    }
    return (json.dumps(fields, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
