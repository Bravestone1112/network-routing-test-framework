#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "ERROR: run this script with sudo."
  echo "Example: sudo bash scripts/cleanup_topology.sh"
  exit 1
fi

echo "Cleaning framework namespaces..."
while read -r namespace; do
  if [[ -n "${namespace}" ]]; then
    echo "Deleting namespace ${namespace}"
    ip netns delete "${namespace}" || true
  fi
done < <(ip netns list | awk '/^rt-/ {print $1}')

echo "Cleaning temporary runtime files..."
rm -rf /tmp/network-routing-test-framework
mkdir -p /tmp/network-routing-test-framework

echo "Cleanup complete."
