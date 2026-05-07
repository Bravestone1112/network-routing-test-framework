"""OSPF convergence tests."""

import pytest


@pytest.mark.integration
@pytest.mark.ospf
def test_ospf_route_convergence_between_edge_routers(ospf_topology):
    """r1 should learn r3 loopback and r3 should learn r1 loopback."""

    r1 = ospf_topology.routers["r1"]
    r3 = ospf_topology.routers["r3"]

    r1_convergence = r1.wait_for_route("3.3.3.3/32", timeout_seconds=60)
    r3_convergence = r3.wait_for_route("1.1.1.1/32", timeout_seconds=60)

    assert r1.has_route("3.3.3.3/32")
    assert r3.has_route("1.1.1.1/32")
    assert r1_convergence < 60
    assert r3_convergence < 60
