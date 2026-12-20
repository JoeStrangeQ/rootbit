#!/bin/bash
set -eu
cd "$(dirname "$0")"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target}"
for case in counter vault escrow; do
    for impl in pinocchio rust anchor; do
        cargo +1.95.0-sbpf-solana-v1.57 build -p "bench-$impl" --release --target sbpfv3-solana-solana --locked --features "$case" -j3
        mkdir -p "../bin/$impl"
        "$HOME/.cache/solana/v1.57/platform-tools/llvm/bin/llvm-objcopy" --strip-sections "$CARGO_TARGET_DIR/sbpfv3-solana-solana/release/bench_$impl.so" "../bin/$impl/$case.so"
    done
done
