#!/usr/bin/env bash
set -euo pipefail
repo=$PWD
data=$(realpath "${1:?prepared replay directory}")
ref=$(realpath "${2:?lean-rattle checkout}")
test "$(git -C "$ref" rev-parse HEAD)" = d9db05979dbe443e50ad96aaa45c0f5a1b36365a
(cd "$data"; sha256sum --quiet -c "$repo/compare/inputs.sha256")
mkdir -p "$data/extended"
python3 compare/full.py "$ref" --development > "$data/extended/full.csv"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$data/target}"
cargo +stable build --offline --locked --manifest-path suite/harness/Cargo.toml --bin decisions
exe=$(realpath "$CARGO_TARGET_DIR/debug/decisions")
cd "$data/extended"
test ! -L bin || { echo "Use a fresh replay directory" >&2; exit 1; }
cp -r ../bin .
python3 "$repo/rootbit.py" --compact-errors --no-short-power "$repo/compare/full.root" -o bin/rootbit/full.so
export exe
printf '%s\n' rootbit rattle c rust anchor pinocchio quasar typesol lean assembly sated |
  xargs -P "${JOBS:-5}" -n1 bash -ec '"$exe" --full "$1" > "$1.csv"' _
