#!/usr/bin/env bash
# On an ephemeral Ubuntu runner with Rust, Node 22, Docker, elan and zstd.
set -euo pipefail
export W=$(mktemp -d)
export PLATFORM_TOOLS="$HOME/.cache/solana/v1.57/platform-tools"
export SBF_INCLUDE="$W/solana/sdk/sbf/c/inc"
export RATTLE_ROOT="$W/anthropic/rattle"
export RATTLE_BIN="$W/compiler"
fetch_source() {
  mkdir -p "$3"
  curl --retry 3 -fsSL "https://codeload.github.com/$1/tar.gz/$2" |
    tar -xz --strip-components=1 -C "$3"
}
mkdir -p "$PLATFORM_TOOLS"
curl --retry 3 -fsSL https://github.com/anza-xyz/platform-tools/releases/download/v1.57/platform-tools-linux-x86_64.tar.bz2 |
  tar -xj -C "$PLATFORM_TOOLS"
rustup toolchain link 1.95.0-sbpf-solana-v1.57 "$PLATFORM_TOOLS/rust"
fetch_source solana-labs/solana v1.18.26 "$W/solana"
fetch_source blueshift-gg/quasar b0de7db4cd271654a2dcf78807dd865e98e0b339 "$W/quasar"
fetch_source aeyakovenko/lean-svm 5b2e20c21a541cbc9bd908e2ec41543d656b4dc7 "$W/lean-source"
fetch_source anthropics/rattle 3237c1496bb7566637d2bacf51c67d8c984d4e56 "$W/anthropic"
git clone https://github.com/Lean-Client/lean-rattle.git "$W/lean-rattle"
git -C "$W/lean-rattle" checkout d9db05979dbe443e50ad96aaa45c0f5a1b36365a
curl --retry 3 -fsSL https://github.com/Decryptu/rattle-prebuilt/releases/download/build-3237c1496/rattle-bootstrapped.tar.zst -o "$W/rattle.zst"
echo "90d6f508b55c08c34d7ed2f948891975eb593b5cfc6d047a7a9200d4191fb03c  $W/rattle.zst" | sha256sum -c -
tar --zstd -xOf "$W/rattle.zst" rattle/rattle/build/rattle > "$RATTLE_BIN"
echo "f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0  $RATTLE_BIN" | sha256sum -c -
chmod 755 "$RATTLE_BIN"
# Only the upstream network-disabled container invokes this experimental snapshot.
docker pull debian:bookworm-slim
(
  cd suite
  python3 generate.py
  python3 hand.py
  cp -r ../bench/rust "$W/rsbuild"
  mkdir -p "$W/qbuild/src" "$W/lean/app" "$W/tscli"
  cp src/templates/Cargo.* "$W/qbuild/"
  cp src/templates/quasar.rs "$W/qbuild/src/lib.rs"
  for pkg in rsbuild qbuild; do
    cargo +stable fetch --locked --manifest-path "$W/$pkg/Cargo.toml"
  done
  for impl in rust pinocchio anchor quasar; do bash rust.sh "$W" "$impl"; done
  cp -r "$W/lean-source/LeanSVM" "$W/lean-source/lean-toolchain" ../bench/lean/lakefile.toml src/*.lean "$W/lean/app/"
  (
    cd "$W/lean/app"
    lake build LeanSVM.Compiler.Driver LeanSVM.CPI
    export LEAN_PATH="$PWD/.lake/build/lib/lean:$PWD"
    lean -o Kernels.olean Kernels.lean
    lean --run EmitK.lean
  )
  npm install --prefix "$W/tscli" --ignore-scripts --no-audit --no-fund @typesol/cli@0.38.0
  bash native.sh "$W"
)
cargo +stable fetch --locked --manifest-path suite/harness/Cargo.toml
bash compare/replay.sh "$W/replay" "$W/lean-rattle" "$W"
