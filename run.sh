#!/usr/bin/bash
set -euo pipefail

python3 -m venv .venv || true
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt

python -m src.pipeline

echo "Done. Check outputs/scored_actions.csv"