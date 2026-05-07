#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: run this script with sudo."
  echo "Example: sudo bash scripts/setup_host.sh"
  exit 1
fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "ERROR: this setup script currently supports Debian/Ubuntu systems with apt-get."
  echo "Install these packages manually: python3 python3-venv python3-pip iproute2 iputils-ping tcpdump frr frr-pythontools"
  exit 1
fi

echo "Updating apt package index..."
apt-get update

echo "Installing network simulation dependencies..."
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  python3 \
  python3-venv \
  python3-pip \
  iproute2 \
  iputils-ping \
  tcpdump \
  frr \
  frr-pythontools

echo "Enabling IPv4 forwarding for routing simulation..."
sysctl -w net.ipv4.ip_forward=1 >/dev/null

echo "Creating framework runtime directory..."
mkdir -p /tmp/network-routing-test-framework

echo "Host setup complete."
echo "Next:"
echo "  python3 -m venv .venv"
echo "  source .venv/bin/activate"
echo "  pip install -r requirements.txt"
