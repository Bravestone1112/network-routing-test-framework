"""Route table parsing helpers."""

from __future__ import annotations

from dataclasses import dataclass
from ipaddress import ip_network


@dataclass(frozen=True)
class RouteEntry:
    prefix: str
    protocol: str
    raw: str


def parse_linux_routes(output: str) -> list[RouteEntry]:
    """Parse common `ip route` output into route entries.

    Linux route output varies by route source. For our assertions we only need
    a stable prefix and a rough protocol label.
    """

    routes: list[RouteEntry] = []
    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        parts = stripped.split()
        prefix = parts[0]
        protocol = "kernel"
        if "proto" in parts:
            proto_index = parts.index("proto")
            if proto_index + 1 < len(parts):
                protocol = parts[proto_index + 1]
        elif prefix == "default":
            protocol = "default"

        routes.append(RouteEntry(prefix=prefix, protocol=protocol, raw=stripped))

    return routes


def route_exists(output: str, prefix: str) -> bool:
    return any(_same_prefix(route.prefix, prefix) for route in parse_linux_routes(output))


def _same_prefix(route_prefix: str, expected_prefix: str) -> bool:
    if route_prefix == expected_prefix:
        return True
    if route_prefix == "default" or expected_prefix == "default":
        return False

    try:
        route_network = ip_network(_normalize_host_prefix(route_prefix), strict=False)
        expected_network = ip_network(_normalize_host_prefix(expected_prefix), strict=False)
    except ValueError:
        return False

    return route_network == expected_network


def _normalize_host_prefix(prefix: str) -> str:
    if "/" in prefix:
        return prefix
    if ":" in prefix:
        return f"{prefix}/128"
    return f"{prefix}/32"
