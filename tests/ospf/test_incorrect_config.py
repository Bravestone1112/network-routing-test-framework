"""Incorrect OSPF configuration detection tests."""

import pytest

from framework.protocols.ospf import OspfConfig, OspfNetwork
from framework.routers.config_renderer import ConfigRenderer


@pytest.mark.ospf
def test_ospf_config_validation_rejects_missing_networks():
    bad_config = OspfConfig(router_id="1.1.1.1", networks=())

    with pytest.raises(ValueError, match="at least one network"):
        bad_config.validate()


@pytest.mark.integration
@pytest.mark.ospf
def test_missing_loopback_advertisement_prevents_route_learning(built_ospf_topology):
    """If r3 does not advertise its loopback, r1 should not learn it."""

    renderer = ConfigRenderer(built_ospf_topology.template_dir)
    r1 = built_ospf_topology.routers["r1"]
    r3 = built_ospf_topology.routers["r3"]

    bad_r3_config = OspfConfig(
        router_id="3.3.3.3",
        networks=(
            OspfNetwork("10.0.13.0/30"),
            OspfNetwork("10.0.23.0/30"),
        ),
        passive_interfaces=("lo",),
    )
    r3.write_ospf_config(bad_r3_config, renderer)

    built_ospf_topology.start_ospf()

    with pytest.raises(TimeoutError):
        r1.wait_for_route("3.3.3.3/32", timeout_seconds=15, interval_seconds=1)
