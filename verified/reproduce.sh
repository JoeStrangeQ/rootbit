#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p dist/proofs
python3 verified/build.py
for action in swap stake repay fill; do
    cmp "verified/$action.so" "integrated/bin/rootbit/$action.so"
    python3 rootbit.py verify "verified/$action.root" --equivalence \
        --against "integrated/bin/rootbit/$action.so" -o "dist/proofs/$action.json"
done
python3 rootbit.py verify verified/transfer.root --equivalence -o dist/proofs/transfer.json
for file in verified/cpi/*.root; do
    python3 rootbit.py verify "$file" --equivalence -o "dist/proofs/$(basename "$file" .root).json"
done
