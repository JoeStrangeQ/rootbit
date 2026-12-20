#!/usr/bin/env bash
# Check the IR contract on both layouts and compare emitted bytes to measured ELFs.
set -eu
D=$(realpath "$1")
for impl in rootbit matched; do
  for p in suite/src/*/program.root; do
    g=$(basename "$(dirname "$p")")
    src="$D/$impl-$g.root"
    sed '/^account cell/a invariant cell.kind == old(cell.kind)' "$p" > "$src"
    if [ "$impl" = matched ]; then
      sed -i 's/tag:u8/tag:u64/;s/account cell mut/account cell signer mut/' "$src"
    fi
    python3 rootbit.py verify --compact-errors "$src" --equivalence --against "$D/bin/$impl/$g.so" -o "$src.json"
    python3 rootbit.py --compact-errors "$src" -o "$src.so"
    cmp "$src.so" "$D/bin/$impl/$g.so"
  done
done
