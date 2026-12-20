#!/usr/bin/env bash
set -euo pipefail
data=$(mktemp -d)
trap 'rm -rf "$data"' EXIT
python3 rootbit.py examples/v24/portfolio.root -o "$data/portfolio.so"
python3 rootbit.py --no-opt examples/v24/portfolio.root -o "$data/control.so"
python3 rootbit.py examples/v24/move.root -o "$data/move.so"
cargo +stable run --offline --release --locked --manifest-path suite/harness/Cargo.toml --bin differential -- "$data" "${1:-240024}" "${2:-10000}"
