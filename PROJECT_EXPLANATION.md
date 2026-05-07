# Project Explanation

This project simulates a small routed network and tests OSPF behavior automatically.

## Big Picture

The framework creates fake routers on Linux using network namespaces.

Each router gets:

- Its own namespace
- Its own interfaces
- Its own routing table
- FRRouting daemons

The routers are connected using virtual Ethernet links.

Then pytest runs tests against the simulated network.

## Topology

```text
        10.0.13.0/30
     +----------------+
     |                |
    r1 ---- r2 ---- r3
      10.0.12.0/30  10.0.23.0/30
```

Loopbacks:

- r1: `1.1.1.1/32`
- r2: `2.2.2.2/32`
- r3: `3.3.3.3/32`

## Execution Flow

1. pytest starts a fixture.
2. The fixture creates namespaces `rt-r1`, `rt-r2`, and `rt-r3`.
3. The topology manager creates veth links between routers.
4. Each router gets loopback and interface IP addresses.
5. Jinja2 renders FRRouting config.
6. FRR starts `zebra` and `ospfd`.
7. OSPF neighbors form.
8. Routes are installed.
9. Tests check routes, ping, failure recovery, and packet captures.
10. The fixture tears everything down.

## Why Each Layer Exists

## Command Runner

Runs Linux commands consistently.

Without this, command execution would be copied everywhere.

## Namespace Layer

Creates fake routers.

Each namespace acts like a separate router.

## Link Layer

Creates fake cables.

Veth pairs connect router namespaces.

## Router Layer

Gives tests clean methods like:

```python
r1.has_route("3.3.3.3/32")
r1.ping("3.3.3.3")
```

## Protocol Layer

Models OSPF and BGP configuration.

This keeps protocol-specific logic separate.

## Failure Layer

Breaks the network intentionally.

This tests recovery and negative behavior.

## Packet Layer

Captures and parses tcpdump output.

This proves OSPF packets are actually present.

## Reporting Layer

Writes readable results and artifacts.

This helps debugging and CI review.

## How to Run on Linux

```bash
sudo bash scripts/setup_host.sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo -E .venv/bin/pytest -m ospf -q
```

## How to Run Safe Tests Anywhere

```bash
pytest -q
```

On Windows, Linux-only routing tests will skip.

## Summary

The project is a compact routing protocol test lab. It builds a virtual network, runs real FRRouting protocol daemons, validates OSPF behavior with pytest, injects failures, captures packets, and stores useful artifacts for troubleshooting.
