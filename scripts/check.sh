#!/usr/bin/env bash
# Lance les mêmes contrôles que la CI. À exécuter avant chaque push.
set -euo pipefail
cd "$(dirname "$0")/.."

ruff check .
ruff format --check .
pytest -q
