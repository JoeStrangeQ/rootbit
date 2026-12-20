#!/usr/bin/env bash
set -euo pipefail
data=$(realpath "${1:?prepared replay directory}")
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$data/target}"
exe=$(realpath "$CARGO_TARGET_DIR/debug/decisions")
trial="$data/extended/short"
mkdir -p "$trial/bin/rootbit"
python3 rootbit.py --compact-errors --short-power compare/full.root -o "$trial/bin/rootbit/full.so"
cd "$trial"
ln -sfn ../full.csv full.csv
"$exe" --full rootbit > rootbit.csv
