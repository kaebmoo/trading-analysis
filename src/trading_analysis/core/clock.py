"""Injectable source of aware UTC instants."""

from collections.abc import Callable
from datetime import UTC, datetime

type Clock = Callable[[], datetime]


def system_clock() -> datetime:
    """Return the current UTC instant."""
    return datetime.now(UTC)
