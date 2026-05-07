"""Shared pytest fixtures and test import setup."""

import os
from pathlib import Path
import platform
import shutil
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from framework.topology.topology_manager import TopologyManager
from framework.utils.command import CommandRunner


def _has_root_privileges() -> bool:
    return hasattr(os, "geteuid") and os.geteuid() == 0


def _require_linux_routing_lab() -> None:
    if platform.system() != "Linux":
        pytest.skip("Linux network namespaces are required for routing simulation")
    if not _has_root_privileges():
        pytest.skip("routing simulation tests must run as root")

    required_commands = ["ip", "ping", "tc", "tcpdump", "vtysh"]
    missing = [command for command in required_commands if shutil.which(command) is None]
    if missing:
        pytest.skip(f"missing required Linux networking commands: {missing}")

    required_daemons = ["/usr/lib/frr/zebra", "/usr/lib/frr/ospfd"]
    missing_daemons = [daemon for daemon in required_daemons if not Path(daemon).exists()]
    if missing_daemons:
        pytest.skip(f"missing FRRouting daemons: {missing_daemons}")

    pytest.importorskip("jinja2")


@pytest.fixture
def routing_lab_ready():
    _require_linux_routing_lab()


@pytest.fixture
def built_ospf_topology(routing_lab_ready):
    topology = TopologyManager(template_dir=PROJECT_ROOT / "templates")
    cleanup_runner = CommandRunner()
    cleanup_runner.run(["bash", str(PROJECT_ROOT / "scripts" / "cleanup_topology.sh")])

    try:
        topology.build_three_router_ospf_topology()
        yield topology
    finally:
        topology.teardown()
        cleanup_runner.run(["bash", str(PROJECT_ROOT / "scripts" / "cleanup_topology.sh")], check=False)


@pytest.fixture
def ospf_topology(built_ospf_topology):
    built_ospf_topology.start_ospf()
    return built_ospf_topology
