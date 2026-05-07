"""Topology lifecycle manager."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from framework.protocols.ospf import OspfConfig, OspfNetwork
from framework.routers.config_renderer import ConfigRenderer
from framework.routers.frr_router import FrrRouter
from framework.topology.link import LinkEndpoint, VethLink
from framework.utils.command import CommandRunner


@dataclass
class TopologyManager:
    """Creates and tears down the three-router test topology."""

    runner: CommandRunner = field(default_factory=CommandRunner)
    template_dir: Path = Path("templates")
    routers: dict[str, FrrRouter] = field(default_factory=dict)
    links: dict[str, VethLink] = field(default_factory=dict)

    def build_three_router_ospf_topology(self) -> None:
        self.routers = {
            "r1": FrrRouter("r1", "1.1.1.1/32", runner=self.runner),
            "r2": FrrRouter("r2", "2.2.2.2/32", runner=self.runner),
            "r3": FrrRouter("r3", "3.3.3.3/32", runner=self.runner),
        }

        for router in self.routers.values():
            router.namespace.create()
            router.configure_loopback()
            router.enable_ipv4_forwarding()

        self.links = {
            "r1-r2": VethLink(
                "r1-r2",
                LinkEndpoint("rt-r1", "r1-eth12", "10.0.12.1/30"),
                LinkEndpoint("rt-r2", "r2-eth21", "10.0.12.2/30"),
                self.runner,
            ),
            "r2-r3": VethLink(
                "r2-r3",
                LinkEndpoint("rt-r2", "r2-eth23", "10.0.23.1/30"),
                LinkEndpoint("rt-r3", "r3-eth32", "10.0.23.2/30"),
                self.runner,
            ),
            "r1-r3": VethLink(
                "r1-r3",
                LinkEndpoint("rt-r1", "r1-eth13", "10.0.13.1/30"),
                LinkEndpoint("rt-r3", "r3-eth31", "10.0.13.2/30"),
                self.runner,
            ),
        }

        for link in self.links.values():
            link.create()

        self._register_router_interfaces()
        self._write_ospf_configs()

    def start_ospf(self) -> None:
        for router in self.routers.values():
            router.start_ospf()

    def teardown(self) -> None:
        for router in self.routers.values():
            router.stop_frr()
        for link in self.links.values():
            link.delete()
        for router in self.routers.values():
            router.namespace.delete()

    def _register_router_interfaces(self) -> None:
        self.routers["r1"].add_interface("r1-eth12", "10.0.12.1/30")
        self.routers["r1"].add_interface("r1-eth13", "10.0.13.1/30")
        self.routers["r2"].add_interface("r2-eth21", "10.0.12.2/30")
        self.routers["r2"].add_interface("r2-eth23", "10.0.23.1/30")
        self.routers["r3"].add_interface("r3-eth32", "10.0.23.2/30")
        self.routers["r3"].add_interface("r3-eth31", "10.0.13.2/30")

    def _write_ospf_configs(self) -> None:
        renderer = ConfigRenderer(self.template_dir)
        ospf_configs = {
            "r1": OspfConfig(
                router_id="1.1.1.1",
                networks=(
                    OspfNetwork("1.1.1.1/32"),
                    OspfNetwork("10.0.12.0/30"),
                    OspfNetwork("10.0.13.0/30"),
                ),
                passive_interfaces=("lo",),
            ),
            "r2": OspfConfig(
                router_id="2.2.2.2",
                networks=(
                    OspfNetwork("2.2.2.2/32"),
                    OspfNetwork("10.0.12.0/30"),
                    OspfNetwork("10.0.23.0/30"),
                ),
                passive_interfaces=("lo",),
            ),
            "r3": OspfConfig(
                router_id="3.3.3.3",
                networks=(
                    OspfNetwork("3.3.3.3/32"),
                    OspfNetwork("10.0.13.0/30"),
                    OspfNetwork("10.0.23.0/30"),
                ),
                passive_interfaces=("lo",),
            ),
        }

        for router_name, ospf_config in ospf_configs.items():
            self.routers[router_name].write_ospf_config(ospf_config, renderer)
