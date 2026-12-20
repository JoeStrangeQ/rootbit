#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
cargo +stable build --locked --manifest-path harness/Cargo.toml
runner="${CARGO_TARGET_DIR:-$PWD/harness/target}/debug/rootbit-bench"
first=1
for seed in 9 10 11; do
    for impl in v05 v061 rootbit anchor pinocchio rust lean assembly c typesol quasar; do
        if [[ "$first" == 1 ]]; then
            "$runner" "$impl" "$seed"
            first=0
        else
            "$runner" "$impl" "$seed" | tail -n +2
        fi
    done
done
