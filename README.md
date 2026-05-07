# Network Routing Test Automation Framework

A Python-based routing protocol test automation framework for validating OSPF behavior in a simulated Linux lab.

The framework uses Linux network namespaces as routers, veth pairs as links, FRRouting as the routing stack, and pytest as the test runner. It is designed to demonstrate production SDET patterns for IP routing validation: topology setup, protocol configuration, route convergence checks, failure injection, packet capture, reporting, and CI.

## Capabilities

- Builds a three-router routed topology using Linux namespaces and veth links
- Generates FRRouting OSPF and BGP configuration with Jinja2 templates
- Validates OSPF convergence, route timeout behavior, and end-to-end reachability
- Injects network failures such as link down, packet loss, delay, and bad routes
- Captures and parses OSPF packets with tcpdump
- Provides reusable router, topology, command, route, ping, SSH, packet, and reporting modules
- Runs fast unit tests on any platform and privileged integration tests on Linux
- Includes GitHub Actions workflow for automated validation and report artifacts

## Topology

```text
        10.0.13.0/30
     +----------------+
     |                |
    r1 ---- r2 ---- r3
      10.0.12.0/30  10.0.23.0/30
```

Loopbacks:

- `r1`: `1.1.1.1/32`
- `r2`: `2.2.2.2/32`
- `r3`: `3.3.3.3/32`

## Project Structure

```text
framework/
  failures/      Failure injection with iproute2 and tc netem
  packet/        tcpdump capture and OSPF packet parsing
  protocols/     OSPF and BGP configuration models
  reporting/     HTML report helpers
  routers/       Router and FRRouting abstractions
  topology/      Namespace and veth topology management
  utils/         Command execution, ping, route parsing, SSH, logging, wait helpers
tests/
  ospf/          Linux integration tests for OSPF behavior
  bgp/           BGP config rendering coverage
templates/       FRRouting Jinja2 templates
scripts/         Host setup, cleanup, and test runner scripts
artifacts/       Logs, packet captures, and reports
```

## Quick Start

Install dependencies on Ubuntu:

```bash
sudo bash scripts/setup_host.sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run platform-safe tests:

```bash
pytest -q
```

Run Linux OSPF integration tests:

```bash
sudo -E .venv/bin/pytest -m ospf -q
```

Generate an HTML pytest report:

```bash
pytest -q --html=artifacts/reports/pytest-report.html --self-contained-html
```

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md): framework design and module responsibilities
- [SETUP.md](SETUP.md): Linux setup and execution guide
- [PROJECT_EXPLANATION.md](PROJECT_EXPLANATION.md): plain-language runtime walkthrough

## Notes

The full routing simulation requires Linux, root privileges, FRRouting, `iproute2`, `tc`, and `tcpdump`. On Windows, the Linux-only integration tests are skipped while unit tests continue to validate parsing, command generation, configuration rendering, and report generation.
