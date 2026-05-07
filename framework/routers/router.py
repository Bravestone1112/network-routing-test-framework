"""Base router abstraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from framework.topology.namespace import NetworkNamespace
from framework.utils.command import CommandResult, CommandRunner
from framework.utils.ping import ping_from_namespace
from framework.utils.routes import route_exists
from framework.utils.wait import wait_until


@dataclass(frozen=True)
class RouterInterface:
    name: str
    ip_cidr: str


@dataclass
class Router:
    """Common behavior for a simulated router."""

    name: str
    loopback: str
    runner: CommandRunner = field(default_factory=CommandRunner)
    namespace_prefix: str = "rt"
    interfaces: dict[str, RouterInterface] = field(default_factory=dict)

    @property
    def namespace_name(self) -> str:
        return f"{self.namespace_prefix}-{self.name}"

    @property
    def namespace(self) -> NetworkNamespace:
        return NetworkNamespace(self.namespace_name, self.runner)

    def run(
        self,
        command: Sequence[str],
        *,
        check: bool = True,
        timeout: int = 30,
    ) -> CommandResult:
        return self.namespace.run(command, check=check, timeout=timeout)

    def add_interface(self, name: str, ip_cidr: str) -> None:
        self.interfaces[name] = RouterInterface(name=name, ip_cidr=ip_cidr)

    def configure_loopback(self) -> None:
        self.run(["ip", "addr", "add", self.loopback, "dev", "lo"], check=False)
        self.run(["ip", "link", "set", "lo", "up"])

    def enable_ipv4_forwarding(self) -> None:
        self.run(["sysctl", "-w", "net.ipv4.ip_forward=1"])

    def get_routes(self) -> str:
        return self.run(["ip", "route"]).stdout

    def has_route(self, prefix: str) -> bool:
        return route_exists(self.get_routes(), prefix)

    def wait_for_route(
        self,
        prefix: str,
        *,
        timeout_seconds: float = 30.0,
        interval_seconds: float = 1.0,
    ) -> float:
        return wait_until(
            lambda: self.has_route(prefix),
            timeout_seconds=timeout_seconds,
            interval_seconds=interval_seconds,
        )

    def wait_for_route_absent(
        self,
        prefix: str,
        *,
        timeout_seconds: float = 30.0,
        interval_seconds: float = 1.0,
    ) -> float:
        return wait_until(
            lambda: not self.has_route(prefix),
            timeout_seconds=timeout_seconds,
            interval_seconds=interval_seconds,
        )

    def ping(self, target: str, *, count: int = 3, timeout_seconds: int = 5) -> bool:
        return ping_from_namespace(
            self.namespace_name,
            target,
            count=count,
            timeout_seconds=timeout_seconds,
            runner=self.runner,
        )
