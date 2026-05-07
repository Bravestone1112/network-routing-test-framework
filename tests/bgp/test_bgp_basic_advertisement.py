"""BGP configuration rendering coverage."""

from pathlib import Path

import pytest

from framework.protocols.bgp import BgpConfig, BgpNeighbor
from framework.routers.config_renderer import ConfigRenderer
from framework.routers.frr_router import FrrRouter


def test_bgp_config_renders_neighbor_and_network():
    pytest.importorskip("jinja2")

    renderer = ConfigRenderer(Path("templates"))
    router = FrrRouter("r1", "1.1.1.1/32")
    config = BgpConfig(
        local_as=65001,
        router_id="1.1.1.1",
        neighbors=(BgpNeighbor("10.0.12.2", 65002),),
        networks=("1.1.1.1/32",),
    )

    rendered = router.render_bgp_config(config, renderer)

    assert "router bgp 65001" in rendered
    assert "neighbor 10.0.12.2 remote-as 65002" in rendered
    assert "network 1.1.1.1/32" in rendered
