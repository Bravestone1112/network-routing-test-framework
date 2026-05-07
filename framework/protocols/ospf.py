"""OSPF configuration model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OspfNetwork:
    """Network statement advertised by OSPF."""

    prefix: str
    area: str = "0.0.0.0"


@dataclass(frozen=True)
class OspfConfig:
    """Minimal OSPF configuration needed by FRRouting."""

    router_id: str
    networks: tuple[OspfNetwork, ...]
    passive_interfaces: tuple[str, ...] = ()

    def validate(self) -> None:
        if not self.router_id:
            raise ValueError("OSPF router_id is required")
        if not self.networks:
            raise ValueError("OSPF requires at least one network")
