set -eu
cd "$(dirname "$0")"
w=$(realpath "$1")
scratch=$(mktemp -d)
cp -r ../bench/rust "$scratch/rsbuild"
cp -r quasar "$scratch/qbuild"
mkdir -p "$scratch/qbuild/src"
ln -s "$w/quasar" "$scratch/quasar"
obj=$HOME/.cache/solana/v1.57/platform-tools/llvm/bin/llvm-objcopy
for i in ${2:-rust pinocchio anchor quasar};do
 mkdir -p bin/$i
 pkg=$scratch/rsbuild/$i; lib=bench_$i; target=$w/fresh
 if [ "$i" = quasar ];then pkg=$scratch/qbuild;lib=kernels;target=$w/qbuild/target;fi
 cp "$i.rs" "$pkg/src/lib.rs"
 mode=0
 for g in swap stake repay fill;do
  mode=$((mode+1))
  { echo "const MODE:u8=$mode;"; cat common.rs; } >"$pkg/src/common.rs"
  CARGO_TARGET_DIR=$target cargo +1.95.0-sbpf-solana-v1.57 build --offline --locked --release --target sbpfv3-solana-solana --manifest-path "$pkg/Cargo.toml"
  "$obj" --strip-sections "$target/sbpfv3-solana-solana/release/$lib.so" "bin/$i/$g.so"
 done
done
