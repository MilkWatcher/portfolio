#!/usr/bin/env bash
# Rebuild teamireland/index.html and teamireland/rivals.html from src/data.
# Needs python3 with scipy (pip install scipy).
set -euo pipefail
cd "$(dirname "$0")"
python3 build_data.py
python3 build_rivals.py
python3 build_strategy.py
python3 render.py data/data.json ../index.html
python3 render_rivals.py data/rivals.json data/strategy.json ../rivals.html
