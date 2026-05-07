"""Command execution helpers used by the framework."""

from __future__ import annotations

from dataclasses import dataclass
import logging
import subprocess
from typing import Sequence

LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class CommandResult:
    """Normalized command result returned by all command runners."""

    command: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str


class CommandError(RuntimeError):
    """Raised when a command exits with a non-zero status."""

    def __init__(self, result: CommandResult) -> None:
        self.result = result
        command_text = " ".join(result.command)
        super().__init__(
            f"Command failed with exit code {result.returncode}: {command_text}\n"
            f"stdout: {result.stdout}\n"
            f"stderr: {result.stderr}"
        )


class CommandRunner:
    """Small wrapper around subprocess with consistent logging and errors."""

    def run(
        self,
        command: Sequence[str],
        *,
        check: bool = True,
        timeout: int = 30,
    ) -> CommandResult:
        if not command:
            raise ValueError("command must not be empty")

        command_tuple = tuple(str(part) for part in command)
        LOG.debug("Running command: %s", " ".join(command_tuple))

        completed = subprocess.run(
            command_tuple,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        result = CommandResult(
            command=command_tuple,
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )

        if check and result.returncode != 0:
            LOG.error("Command failed: %s", " ".join(command_tuple))
            raise CommandError(result)

        return result

    def run_in_namespace(
        self,
        namespace: str,
        command: Sequence[str],
        *,
        check: bool = True,
        timeout: int = 30,
    ) -> CommandResult:
        """Run a command inside a Linux network namespace."""

        return self.run(
            ["ip", "netns", "exec", namespace, *command],
            check=check,
            timeout=timeout,
        )
