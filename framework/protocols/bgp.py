"""BGP configuration model.

BGP is included as a lightweight model now so the framework has a clean
extension point. Full BGP tests come after the OSPF path is complete.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BgpNeighbor:
    address: str
    remote_as: int


@dataclass(frozen=True)
class BgpConfig:
    local_as: int
    router_id: str
    neighbors: tuple[BgpNeighbor, ...]
    networks: tuple[str, ...] = ()
