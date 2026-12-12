"""Single source of "now" so lifecycle rules (key TTL, AFK, task expiry) are testable."""

from datetime import datetime, timedelta, timezone

_offset = timedelta(0)


def now() -> datetime:
    return datetime.now(timezone.utc) + _offset


def shift(**delta: float) -> None:
    """Move the clock forward, e.g. shift(days=6). Tests only."""
    global _offset
    _offset += timedelta(**delta)


def reset() -> None:
    global _offset
    _offset = timedelta(0)
