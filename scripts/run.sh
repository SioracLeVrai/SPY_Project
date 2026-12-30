#!/usr/bin/env bash
# Lance le dashboard. Avec --sample : prix fictifs, sans internet.
set -euo pipefail
cd "$(dirname "$0")/.."

python -m src.app.dashboard "$@"
