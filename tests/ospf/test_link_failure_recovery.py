"""OSPF link failure recovery tests."""

import pytest

from framework.failures.injector import FailureInjector


@pytest.mark.integration
@pytest.mark.ospf
def test_ospf_recovers_when_direct_link_fails(ospf_topology):
    """Traffic between r1 and r3 should recover through r2."""

    r1 = ospf_topology.routers["r1"]
    direct_link = ospf_topology.links["r1-r3"]
    injector = FailureInjector()

    r1.wait_for_route("3.3.3.3/32", timeout_seconds=60)

    injector.link_down(direct_link)

    recovery_time = r1.wait_for_route("3.3.3.3/32", timeout_seconds=60)

    assert recovery_time < 60
    assert r1.ping("3.3.3.3", count=3, timeout_seconds=3)
