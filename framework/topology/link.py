"""Virtual link abstraction for veth pairs."""

from __future__ import annotations

from dataclasses import dataclass, field

from framework.utils.command import CommandRunner


@dataclass(frozen=True)
class LinkEndpoint:
    """One side of a point-to-point virtual link."""

    namespace: str
    interface: str
    ip_cidr: str


@dataclass
class VethLink:
    """A point-to-point link between two Linux namespaces."""

    name: str
    endpoint_a: LinkEndpoint
    endpoint_b: LinkEndpoint
    runner: CommandRunner = field(default_factory=CommandRunner)

    def create(self) -> None:
        """Create the veth pair and move each side into its namespace."""

        self.runner.run(
            [
                "ip",
                "link",
                "add",
                self.endpoint_a.interface,
                "type",
                "veth",
                "peer",
                "name",
                self.endpoint_b.interface,
            ]
        )
        self.runner.run(
            ["ip", "link", "set", self.endpoint_a.interface, "netns", self.endpoint_a.namespace]
        )
        self.runner.run(
            ["ip", "link", "set", self.endpoint_b.interface, "netns", self.endpoint_b.namespace]
        )
        self.configure_endpoint(self.endpoint_a)
        self.configure_endpoint(self.endpoint_b)

    def configure_endpoint(self, endpoint: LinkEndpoint) -> None:
        self.runner.run_in_namespace(
            endpoint.namespace,
            ["ip", "addr", "add", endpoint.ip_cidr, "dev", endpoint.interface],
        )
        self.runner.run_in_namespace(
            endpoint.namespace,
            ["ip", "link", "set", endpoint.interface, "up"],
        )

    def set_down(self) -> None:
        self.runner.run_in_namespace(
            self.endpoint_a.namespace,
            ["ip", "link", "set", self.endpoint_a.interface, "down"],
        )

    def set_up(self) -> None:
        self.runner.run_in_namespace(
            self.endpoint_a.namespace,
            ["ip", "link", "set", self.endpoint_a.interface, "up"],
        )
        self.runner.run_in_namespace(
            self.endpoint_b.namespace,
            ["ip", "link", "set", self.endpoint_b.interface, "up"],
        )

    def delete(self) -> None:
        self.runner.run_in_namespace(
            self.endpoint_a.namespace,
            ["ip", "link", "delete", self.endpoint_a.interface],
            check=False,
        )
