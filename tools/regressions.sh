#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/bootstrap.py
python3 -m unittest discover -s tests
sha256sum --quiet -c tests/fixtures.sha256
