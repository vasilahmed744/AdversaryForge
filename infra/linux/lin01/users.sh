#!/usr/bin/env bash
set -euo pipefail

getent group ferrow-engineering >/dev/null || groupadd --system ferrow-engineering
for account in ferrowapp backupsvc monitoring; do
  if ! id "${account}" >/dev/null 2>&1; then
    useradd --system --gid ferrow-engineering --home-dir /nonexistent --shell /usr/sbin/nologin "${account}"
  fi
done
