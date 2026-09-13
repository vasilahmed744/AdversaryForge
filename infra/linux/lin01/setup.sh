#!/usr/bin/env bash
# Guarded local baseline setup for the dedicated AdversaryForge LIN01 VM only.
set -euo pipefail

if [[ "${AF_LAB_TARGET:-}" != "LIN01" ]]; then
  echo "Refusing setup: set AF_LAB_TARGET=LIN01 for the dedicated lab host." >&2
  exit 64
fi
if [[ "$(id -u)" -ne 0 ]]; then
  echo "Refusing setup: run as root on the dedicated LIN01 lab host." >&2
  exit 77
fi
if [[ "$(hostname -s)" != "LIN01" ]]; then
  echo "Refusing setup: hostname must be LIN01." >&2
  exit 65
fi
if ! grep -q '^ID=ubuntu' /etc/os-release; then
  echo "Refusing setup: LIN01 is designed for Ubuntu Server." >&2
  exit 66
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
"${script_dir}/users.sh"
"${script_dir}/filesystem.sh"
install -d -m 0750 -o root -g ferrow-engineering /etc/ferrow
printf '%s\n' 'AdversaryForge LIN01 baseline' >/etc/adversaryforge-lab
chmod 0644 /etc/adversaryforge-lab
echo "LIN01 secure baseline directories and service accounts are ready."
