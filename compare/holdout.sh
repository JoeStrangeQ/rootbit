#!/usr/bin/env bash
set -euo pipefail
data=$(realpath "${1:?prepared replay directory}")
ref=$(realpath "${2:?lean-rattle checkout}")
test "$(git -C "$ref" rev-parse HEAD)" = d9db05979dbe443e50ad96aaa45c0f5a1b36365a
dir="$data/extended/holdout"
mkdir -p "$dir/short"
python3 compare/full.py "$ref" --holdout > "$dir/full.csv"
exe=$(realpath "${CARGO_TARGET_DIR:-$data/target}/debug/decisions")
export exe
cd "$dir"
ln -sfn ../bin bin
ln -sfn ../../short/bin short/bin
ln -sfn ../full.csv short/full.csv
printf '%s\n' rootbit rattle c rust anchor pinocchio quasar typesol lean assembly |
  xargs -P "${JOBS:-4}" -n1 bash -ec '"$exe" --full "$1" > "$1.csv"' _
cd short
"$exe" --full rootbit > rootbit.csv
