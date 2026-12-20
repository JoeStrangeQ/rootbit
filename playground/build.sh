#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/playground/vm/target}"
export CFLAGS_wasm32_unknown_unknown="${CFLAGS_wasm32_unknown_unknown:--isystem $(clang -print-resource-dir)/include}"
cargo +stable build --locked --release --target wasm32-unknown-unknown --manifest-path playground/vm/Cargo.toml
"${WASM_BINDGEN:-wasm-bindgen}" --target no-modules --no-typescript --out-dir docs --out-name litesvm "$CARGO_TARGET_DIR/wasm32-unknown-unknown/release/rootbit_playground.wasm"
# Scrub absolute panic source paths, preserving all section lengths.
python3 - <<'PY'
from pathlib import Path
p=Path('docs/litesvm_bg.wasm')
data=p.read_bytes()
for prefix in (Path.cwd(),Path.home()):
    raw=bytes(prefix)
    if len(raw)>1:
        data=data.replace(raw+b'/',b'.'*len(raw)+b'/')
p.write_bytes(data)
PY
