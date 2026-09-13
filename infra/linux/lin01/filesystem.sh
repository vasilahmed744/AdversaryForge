#!/usr/bin/env bash
set -euo pipefail

install -d -m 0750 -o root -g ferrow-engineering /opt/ferrow /opt/ferrow/engineering /opt/ferrow/services /opt/ferrow/scripts
install -d -m 0750 -o ferrowapp -g ferrow-engineering /srv/ferrow /srv/ferrow/documents
install -d -m 0750 -o monitoring -g ferrow-engineering /var/log/ferrow
