#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Install z3-solver==4.13.4.0 in the active Python environment before running.
(python3 tools/bootstrap.py)
(python3 -m unittest discover -s tests)
(bash verified/reproduce.sh)
(python3 tools/package.py && dist/rootbit check examples/v08/update.root)
(node --check editor/extension.js)
(bash defi/features.sh)
(cd defi && python3 report.py | diff -u REPORT.md -)
(bash protocols/run.sh | diff -u protocols/results.csv -)
(bash token22/run.sh)
(python3 registry/build.py)
(bash native/build.sh)
(python3 defi/custody_report.py --routed | diff -u defi/ROUTED.md -)
(python3 defi/custody_report.py | diff -u defi/CUSTODY.md -)
(python3 protocols/replay.py)
(cargo +stable test --locked --manifest-path hooks/Cargo.toml)
(python3 integrated/random_report.py | diff -u integrated/random/REPORT.md -)
(python3 integrated/report.py | diff -u integrated/REPORT.md -)
(bash integrated/run.sh rootbit | diff -u <(grep -E '^(implementation|rootbit),' integrated/results.csv) -)
(cargo +stable run --locked --manifest-path defi/harness/Cargo.toml --example supply)
(python3 rootbit.py integrated/swap.root --emit mjs -o dist/swap.mjs && node tests/client.mjs)
