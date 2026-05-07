"""Route timeout and delay handling tests."""

import pytest


@pytest.mark.integration
@pytest.mark.ospf
def test_route_wait_times_out_before_ospf_starts_then_converges(built_ospf_topology):
    """Route waits should timeout before OSPF and succeed after OSPF starts."""

    r1 = built_ospf_topology.routers["r1"]

    with pytest.raises(TimeoutError):
        r1.wait_for_route("3.3.3.3/32", timeout_seconds=3, interval_seconds=1)

    built_ospf_topology.start_ospf()

    convergence_time = r1.wait_for_route(
        "3.3.3.3/32",
        timeout_seconds=60,
        interval_seconds=1,
    )

    assert convergence_time < 60
