"""Linux network namespace abstraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from framework.utils.command import CommandResult, CommandRunner


@dataclass
class NetworkNamespace:
    """Represents one Linux network namespace used as a router."""

    name: str
    runner: CommandRunner = field(default_factory=CommandRunner)

    def create(self) -> None:
        self.runner.run(["ip", "netns", "add", self.name])
        self.runner.run_in_namespace(self.name, ["ip", "link", "set", "lo", "up"])

    def delete(self) -> None:
        self.runner.run(["ip", "netns", "delete", self.name], check=False)

    def exists(self) -> bool:
        result = self.runner.run(["ip", "netns", "list"], check=False)
        return any(line.split()[0] == self.name for line in result.stdout.splitlines())

    def run(
        self,
        command: Sequence[str],
        *,
        check: bool = True,
        timeout: int = 30,
    ) -> CommandResult:
        return self.runner.run_in_namespace(
            self.name,
            command,
            check=check,
            timeout=timeout,
        )
