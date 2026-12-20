#!/bin/bash
set -eu
cd "$(dirname "$0")"
w=$(realpath "$1")
obj=$HOME/.cache/solana/v1.57/platform-tools/llvm/bin/llvm-objcopy
for impl in "$2"; do
    mkdir -p bin/$impl
    if [ "$impl" = anchor ]; then
       export RUSTFLAGS="--remap-path-prefix=${CARGO_HOME:-$HOME/.cargo}/registry/src=/build/cargo/registry/src"
    fi
    if [ "$impl" = quasar ]; then
       pkg=$w/qbuild; lib=kernels; target=$pkg/target
    else
       pkg=$w/rsbuild/$impl; lib=bench_$impl; target=$w/fresh
    fi
    cp src/templates/$impl.rs "$pkg/src/lib.rs"
    for group in src/*/math.rs; do
        name=$(basename "$(dirname "$group")")
        cp "$group" "$pkg/src/math.rs"
        CARGO_TARGET_DIR=$target cargo +1.95.0-sbpf-solana-v1.57 build --offline --locked --release --target sbpfv3-solana-solana --manifest-path "$pkg/Cargo.toml"
        "$obj" --strip-sections "$target/sbpfv3-solana-solana/release/$lib.so" "bin/$impl/$name.so"
    done
done
