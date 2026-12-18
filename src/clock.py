"""The one place the app reads the clock, so tests can control time; ruff bans the direct calls elsewhere."""

import time
from datetime import UTC, datetime


def utcnow() -> datetime:
    return datetime.now(UTC)


def monotonic() -> float:
    return time.monotonic()
