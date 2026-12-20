#!/usr/bin/env bash
set -eu
D=$(realpath "$1")
mkdir -p "$D/wide"
for pair in 'add +' 'sub -' 'mul *' 'div /' 'rem %'; do
    name=${pair% *}
    cat > "$D/wide/$name.root" <<EOF
program wide
input a:u128 b:u128
account state mut owned value:u128
state.value = a ${pair#* } b
accept
EOF
    python3 rootbit.py "$D/wide/$name.root" -o "$D/wide/$name.so"
done
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$D/target}
cargo +stable build --offline --locked --manifest-path suite/harness/Cargo.toml --bin wide
(cd "$D/wide" && "$CARGO_TARGET_DIR/debug/wide")
