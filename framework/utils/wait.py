"""Polling helpers for asynchronous network state."""

from __future__ import annotations

from time import monotonic, sleep
from typing import Callable


def wait_until(
    condition: Callable[[], bool],
    *,
    timeout_seconds: float = 30.0,
    interval_seconds: float = 1.0,
) -> float:
    """Wait until a condition is true and return elapsed seconds.

    Raises `TimeoutError` when the condition does not become true.
    """

    started_at = monotonic()
    while monotonic() - started_at <= timeout_seconds:
        if condition():
            return monotonic() - started_at
        sleep(interval_seconds)

    raise TimeoutError(f"condition was not true after {timeout_seconds:.1f} seconds")
