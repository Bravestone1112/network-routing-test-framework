"""Packet output parsing helpers."""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class OspfPacketSummary:
    packet_type: str
    source: str | None
    destination: str | None
    raw: str


_IP_PATTERN = re.compile(r"IP\s+([0-9.]+)\s+>\s+([0-9.]+)")


def parse_ospf_packets(tcpdump_text: str) -> list[OspfPacketSummary]:
    """Parse tcpdump text and extract OSPF packet summaries."""

    packets: list[OspfPacketSummary] = []
    for line in tcpdump_text.splitlines():
        lowered = line.lower()
        if "ospf" not in lowered:
            continue

        packet_type = "unknown"
        if "hello" in lowered:
            packet_type = "hello"
        elif "database description" in lowered or "db desc" in lowered:
            packet_type = "database-description"
        elif "link state request" in lowered:
            packet_type = "link-state-request"
        elif "link state update" in lowered:
            packet_type = "link-state-update"
        elif "link state ack" in lowered:
            packet_type = "link-state-ack"

        match = _IP_PATTERN.search(line)
        source = match.group(1) if match else None
        destination = match.group(2) if match else None
        packets.append(
            OspfPacketSummary(
                packet_type=packet_type,
                source=source,
                destination=destination,
                raw=line.strip(),
            )
        )

    return packets


def has_ospf_hello(tcpdump_text: str) -> bool:
    return any(packet.packet_type == "hello" for packet in parse_ospf_packets(tcpdump_text))
