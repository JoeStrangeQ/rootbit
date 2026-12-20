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
for name in muldiv muldiv_up muldiv_strict pow_scaled; do
    args=a,b,d
    if [ "$name" = pow_scaled ]; then args=a,b; fi
    cat > "$D/wide/$name.root" <<EOF
program ratio
input a:u64 b:u64 d:u64
account state mut owned lo:u64 hi:u64
state.lo = $name($args)
state.hi = 0
accept
EOF
    python3 rootbit.py "$D/wide/$name.root" -o "$D/wide/$name.so"
done
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$D/target}
cargo +stable build --offline --locked --manifest-path suite/harness/Cargo.toml --bin wide
(cd "$D/wide" && "$CARGO_TARGET_DIR/debug/wide")
