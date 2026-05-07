"""Network failure injection helpers."""

from __future__ import annotations

from dataclasses import dataclass, field

from framework.topology.link import VethLink
from framework.utils.command import CommandRunner


@dataclass
class FailureInjector:
    """Inject controlled failures into a Linux namespace topology."""

    runner: CommandRunner = field(default_factory=CommandRunner)

    def link_down(self, link: VethLink) -> None:
        """Disable one side of a veth link.

        Effect: OSPF should lose adjacency on that link and reconverge through
        any remaining valid path.
        """

        link.set_down()

    def link_up(self, link: VethLink) -> None:
        """Restore a previously disabled veth link."""

        link.set_up()

    def add_wrong_route(
        self,
        namespace: str,
        prefix: str,
        next_hop: str,
        *,
        metric: int = 1,
    ) -> None:
        """Install a bad static route for negative testing."""

        self.runner.run_in_namespace(
            namespace,
            ["ip", "route", "replace", prefix, "via", next_hop, "metric", str(metric)],
        )

    def remove_route(self, namespace: str, prefix: str) -> None:
        self.runner.run_in_namespace(
            namespace,
            ["ip", "route", "delete", prefix],
            check=False,
        )

    def add_packet_drop(self, namespace: str, interface: str, *, percent: int = 100) -> None:
        """Drop packets on an interface using tc netem."""

        self._validate_percent(percent)
        self.runner.run_in_namespace(
            namespace,
            [
                "tc",
                "qdisc",
                "replace",
                "dev",
                interface,
                "root",
                "netem",
                "loss",
                f"{percent}%",
            ],
        )

    def add_delay(self, namespace: str, interface: str, *, milliseconds: int) -> None:
        """Add artificial latency on an interface using tc netem."""

        if milliseconds < 0:
            raise ValueError("delay must be greater than or equal to 0")
        self.runner.run_in_namespace(
            namespace,
            [
                "tc",
                "qdisc",
                "replace",
                "dev",
                interface,
                "root",
                "netem",
                "delay",
                f"{milliseconds}ms",
            ],
        )

    def clear_netem(self, namespace: str, interface: str) -> None:
        """Remove packet loss or delay from an interface."""

        self.runner.run_in_namespace(
            namespace,
            ["tc", "qdisc", "delete", "dev", interface, "root"],
            check=False,
        )

    @staticmethod
    def _validate_percent(percent: int) -> None:
        if percent < 0 or percent > 100:
            raise ValueError("percent must be between 0 and 100")
