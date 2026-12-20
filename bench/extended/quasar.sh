set -eu
W=$(realpath "$1")
q=$W/qbuild
cp ../rust/common.rs "$q/src/"
for g in counter vault escrow;do
 sed "s/^include!/#[cfg(feature = \"$g\")] include!/" quasar.rs > "$q/src/lib.rs"
 if ! grep -q '^\[features\]' "$q/Cargo.toml";then
 printf '\n[features]\ncounter=[]\nvault=[]\nescrow=[]\n' >> "$q/Cargo.toml"
 fi
 cargo +1.95.0-sbpf-solana-v1.57 build --offline --locked --manifest-path "$q/Cargo.toml" --target sbpfv3-solana-solana --release --features "$g"
 "$HOME/.cache/solana/v1.57/platform-tools/llvm/bin/llvm-objcopy" --strip-sections "$q/target/sbpfv3-solana-solana/release/kernels.so" ../bin/quasar/$g.so
done
