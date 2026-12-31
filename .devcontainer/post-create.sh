#!/usr/bin/env bash
set -euo pipefail
python -m pip install --user -e '.[dev]'
cd studio-ui
npm ci
