#!/usr/bin/env bash
# macOS / Linux: same as setup.ps1. Usage:  bash setup.sh
set -euo pipefail
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m sim.run_day --seed 42
echo "Done. The plot is in outputs/day_seed42.png"
