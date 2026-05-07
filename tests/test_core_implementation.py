from pathlib import Path

import pytest

from framework.protocols.ospf import OspfConfig, OspfNetwork
from framework.routers.config_renderer import ConfigRenderer
from framework.routers.frr_router import FrrRouter
from framework.routers.router import Router
from framework.topology.link import LinkEndpoint, VethLink
from framework.utils.command import CommandResult
from framework.utils.routes import parse_linux_routes, route_exists


class FakeRunner:
    def __init__(self, route_output: str = "") -> None:
        self.commands: list[tuple[str, ...]] = []
        self.route_output = route_output

    def run(self, command, *, check=True, timeout=30):
        command_tuple = tuple(command)
        self.commands.append(command_tuple)
        stdout = self.route_output if command_tuple == ("ip", "route") else ""
        return CommandResult(command_tuple, 0, stdout, "")

    def run_in_namespace(self, namespace, command, *, check=True, timeout=30):
        full_command = ("ip", "netns", "exec", namespace, *tuple(command))
        self.commands.append(full_command)
        stdout = self.route_output if tuple(command) == ("ip", "route") else ""
        return CommandResult(full_command, 0, stdout, "")


def test_parse_linux_routes_detects_protocol_and_prefix():
    output = "\n".join(
        [
            "3.3.3.3 nhid 12 via 10.0.12.2 dev r1-eth12 proto ospf metric 20",
            "10.0.12.0/30 dev r1-eth12 proto kernel scope link src 10.0.12.1",
        ]
    )

    routes = parse_linux_routes(output)

    assert routes[0].prefix == "3.3.3.3"
    assert routes[0].protocol == "ospf"
    assert route_exists(output, "3.3.3.3/32")
    assert route_exists(output, "10.0.12.0/30")


def test_router_has_route_uses_namespace_command_runner():
    runner = FakeRunner("3.3.3.3 via 10.0.12.2 dev r1-eth12 proto ospf\n")
    router = Router("r1", "1.1.1.1/32", runner=runner)

    assert router.has_route("3.3.3.3/32")
    assert (
        "ip",
        "netns",
        "exec",
        "rt-r1",
        "ip",
        "route",
    ) in runner.commands


def test_ospf_config_renderer_outputs_expected_networks():
    pytest.importorskip("jinja2")

    renderer = ConfigRenderer(Path("templates"))
    ospf_config = OspfConfig(
        router_id="1.1.1.1",
        networks=(
            OspfNetwork("1.1.1.1/32"),
            OspfNetwork("10.0.12.0/30"),
        ),
        passive_interfaces=("lo",),
    )
    router = FrrRouter("r1", "1.1.1.1/32")

    rendered = router.render_ospf_config(ospf_config, renderer)

    assert "hostname r1" in rendered
    assert "ospf router-id 1.1.1.1" in rendered
    assert "network 10.0.12.0/30 area 0.0.0.0" in rendered
    assert "passive-interface lo" in rendered


def test_veth_link_create_generates_expected_linux_commands():
    runner = FakeRunner()
    link = VethLink(
        "r1-r2",
        LinkEndpoint("rt-r1", "r1-eth12", "10.0.12.1/30"),
        LinkEndpoint("rt-r2", "r2-eth21", "10.0.12.2/30"),
        runner=runner,
    )

    link.create()

    assert (
        "ip",
        "link",
        "add",
        "r1-eth12",
        "type",
        "veth",
        "peer",
        "name",
        "r2-eth21",
    ) in runner.commands
    assert (
        "ip",
        "netns",
        "exec",
        "rt-r1",
        "ip",
        "addr",
        "add",
        "10.0.12.1/30",
        "dev",
        "r1-eth12",
    ) in runner.commands

