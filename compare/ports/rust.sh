set -euo pipefail
w=$1
d=$2
obj=$HOME/.cache/solana/v1.57/platform-tools/llvm/bin/llvm-objcopy
for imp in rust pinocchio quasar anchor;do
  pkg=$w/rsbuild/$imp; lib=bench_$imp; target=$w/fresh
  if [ "$imp" = quasar ];then pkg=$w/qbuild;lib=kernels;target=$pkg/target; fi
  if [ "$imp" = anchor ];then export RUSTFLAGS="--remap-path-prefix=${CARGO_HOME:-$HOME/.cargo}/registry/src=/build/cargo/registry/src"; fi
  cp "$d/src/$imp.rs" "$pkg/src/lib.rs"
  cp "$d/src/math.rs" "$pkg/src/math.rs"
  CARGO_TARGET_DIR=$target cargo +1.95.0-sbpf-solana-v1.57 build --offline --locked --release --target sbpfv3-solana-solana --manifest-path "$pkg/Cargo.toml"
  "$obj" --strip-sections "$target/sbpfv3-solana-solana/release/$lib.so" "$d/bin/$imp/full.so"
done
