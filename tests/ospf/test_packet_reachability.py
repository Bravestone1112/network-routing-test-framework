"""Packet reachability tests."""

from pathlib import Path
from time import sleep

import pytest

from framework.packet.capture import TcpdumpCapture
from framework.packet.parser import has_ospf_hello


@pytest.mark.integration
@pytest.mark.ospf
def test_packet_reachability_after_ospf_convergence(ospf_topology):
    """Once OSPF converges, r1 should ping r3 loopback."""

    r1 = ospf_topology.routers["r1"]

    r1.wait_for_route("3.3.3.3/32", timeout_seconds=60)

    assert r1.ping("3.3.3.3", count=5, timeout_seconds=3)


@pytest.mark.integration
@pytest.mark.ospf
@pytest.mark.packet
def test_ospf_hello_packets_are_captured(ospf_topology):
    capture = TcpdumpCapture(
        namespace="rt-r1",
        interface="r1-eth12",
        output_file=Path("artifacts/pcaps/r1-eth12-ospf.pcap"),
        packet_filter=("proto", "89"),
    )

    capture.start()
    try:
        sleep(8)
    finally:
        capture.stop()

    tcpdump_text = capture.read_text()

    assert has_ospf_hello(tcpdump_text)
