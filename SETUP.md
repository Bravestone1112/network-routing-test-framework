# Linux Setup Guide

This framework is designed to run the real network simulation on Linux.

Windows is fine for editing the code, but Linux is required for:

- `ip netns`
- `veth` interfaces
- FRRouting daemons
- `tcpdump`
- `tc netem` delay and packet loss

## Recommended Environment

Use one of these:

- Ubuntu 22.04 or 24.04 VM
- WSL2 Ubuntu with systemd enabled
- Linux cloud VM
- Bare-metal Linux lab machine

Run simulation commands with `sudo`, because namespaces, links, packet filters, and tcpdump require elevated privileges.

## Install System Packages

From the project root:

```bash
sudo bash scripts/setup_host.sh
```

The script installs:

- `python3`
- `python3-venv`
- `python3-pip`
- `iproute2`
- `iputils-ping`
- `tcpdump`
- `frr`
- `frr-pythontools`

## Create Python Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Why:

The system packages provide Linux networking and FRRouting. The virtual environment provides Python test dependencies like pytest, Jinja2, Paramiko, and Netmiko.

## Verify Host Readiness

```bash
ip -V
tcpdump --version
vtysh --version
pytest --version
```

Expected result:

Each command should print a version instead of `command not found`.

## Run Platform-Safe Tests

```bash
pytest -q
```

## Run OSPF Simulation Tests

```bash
sudo bash scripts/cleanup_topology.sh
sudo -E .venv/bin/pytest -m ospf -q
```

Why `sudo -E`:

The tests need root privileges for Linux namespaces, but we still want Python to use the virtual environment.

## Cleanup

If a test fails midway and leaves namespaces behind:

```bash
sudo bash scripts/cleanup_topology.sh
```

The cleanup script removes:

- namespaces named `rt-*`
- FRRouting runtime files for this framework under `/tmp/network-routing-test-framework`

## Why This Setup Exists

Network test automation should be repeatable. If every test needs physical routers, cables, manual setup, and console access, it becomes slow and expensive.

This setup lets us test routing behavior automatically in a controlled lab.
