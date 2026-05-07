"""Ping and reachability helpers."""

from __future__ import annotations

from framework.utils.command import CommandRunner


def ping_from_namespace(
    namespace: str,
    target: str,
    *,
    count: int = 3,
    timeout_seconds: int = 5,
    runner: CommandRunner | None = None,
) -> bool:
    active_runner = runner or CommandRunner()
    result = active_runner.run_in_namespace(
        namespace,
        [
            "ping",
            "-c",
            str(count),
            "-W",
            str(timeout_seconds),
            target,
        ],
        check=False,
        timeout=max(timeout_seconds * count + 2, 5),
    )
    return result.returncode == 0
