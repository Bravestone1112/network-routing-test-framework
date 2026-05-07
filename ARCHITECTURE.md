# Architecture

The framework separates routing test intent from the Linux and FRRouting commands required to build the lab.

```text
pytest tests
    |
    v
fixtures and assertions
    |
    v
router, topology, protocol, failure, packet, reporting modules
    |
    v
Linux namespaces, veth links, FRRouting, tcpdump, tc netem
```

## Core Modules

## Topology

Path:

```text
framework/topology/
```

Responsibilities:

- Create Linux network namespaces
- Create veth links
- Assign interface addresses
- Bring links up and down
- Tear down lab state after tests

Primary files:

- `namespace.py`
- `link.py`
- `topology_manager.py`

## Routers

Path:

```text
framework/routers/
```

Responsibilities:

- Represent routers as Python objects
- Run commands inside router namespaces
- Configure loopbacks
- Check routes
- Run ping tests
- Render and write FRRouting configs
- Start and stop FRRouting daemons

Primary files:

- `router.py`
- `frr_router.py`
- `config_renderer.py`

## Protocols

Path:

```text
framework/protocols/
```

Responsibilities:

- Model OSPF and BGP configuration inputs
- Validate required protocol configuration
- Provide structured data to Jinja2 templates

Primary files:

- `ospf.py`
- `bgp.py`

## Failure Injection

Path:

```text
framework/failures/
```

Responsibilities:

- Disable and restore links
- Add packet loss
- Add interface delay
- Install and remove bad static routes

Primary file:

- `injector.py`

## Packet Capture

Path:

```text
framework/packet/
```

Responsibilities:

- Start and stop tcpdump captures
- Store pcap files under `artifacts/pcaps`
- Parse tcpdump text output
- Detect OSPF hello packets

Primary files:

- `capture.py`
- `parser.py`

## Utilities

Path:

```text
framework/utils/
```

Responsibilities:

- Execute commands consistently
- Parse route tables
- Run namespace pings
- Poll asynchronous routing state
- Configure logging
- Provide an SSH transport boundary for real or virtual devices

Primary files:

- `command.py`
- `routes.py`
- `ping.py`
- `wait.py`
- `logger.py`
- `ssh.py`

## Reporting

Path:

```text
framework/reporting/
```

Responsibilities:

- Build simple HTML reports
- Store report artifacts under `artifacts/reports`

Primary file:

- `report.py`

## Test Strategy

The test suite is split into two categories.

Platform-safe tests run on any machine:

- Route parser validation
- Command generation validation
- Failure injection command validation
- OSPF packet parser validation
- HTML report generation
- BGP and OSPF config rendering when Jinja2 is installed

Linux integration tests require root privileges and FRRouting:

- OSPF route convergence
- Link failure recovery
- Incorrect config detection
- Packet reachability
- OSPF hello packet capture
- Route wait timeout and convergence timing

This split keeps local development fast while preserving realistic routing protocol validation on a Linux lab host.
