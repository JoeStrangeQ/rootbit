#!/usr/bin/env bash
set -euo pipefail

mkdir -p "${1:?scratch directory}/bin/rootbit"
dir=$(realpath "$1")
(cd integrated; grep -v ' bin/rootbit/' stress/inputs.sha256 |sha256sum --quiet -c -)
for f in integrated/*.root; do
    python3 rootbit.py "$f" -o "$dir/bin/rootbit/$(basename "$f" .root).so"
done
for name in assembly c rust pinocchio quasar anchor typesol lean; do
    cp -r "integrated/bin/$name" "$dir/bin/"
done
PYTHONPATH=integrated python3 -c 'from stress import generate
print("action,seed,amount,x,y,v")
for row in generate(560033,10000):print(*row,sep=",")' > "$dir/cases.csv"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$dir/target}"
cargo +stable build --release --offline --locked --manifest-path defi/harness/Cargo.toml --example integrated
exe=$(realpath "$CARGO_TARGET_DIR/release/examples/integrated")
export exe
extras=()
for name in crust sated; do
    var="${name^^}_SETTLEMENT"
    src=${!var-}
    if [[ -z "$src" ]]; then
        echo "Excluded $name from settlement (no $var supplied)" >&2
        continue
    fi
    dest="$dir/bin/$name"
    mkdir -p "$dest"
    for op in swap stake repay fill; do
        cp "$src/$op.so" "$dest/$op.so"
    done
    # Compare only the four expected filenames. Do not follow manifest paths.
    (cd "$dest"; sha256sum swap.so stake.so repay.so fill.so) | cmp - "$src/SHA256SUMS"
    extras+=("$name")
done
cd "$dir"
export ROOTBIT_CASES="$dir/cases.csv" ROOTBIT_LIQUIDATION=1
printf '%s\n' rootbit assembly c rust pinocchio quasar anchor typesol lean "${extras[@]}" |
  xargs -P "${JOBS:-5}" -n1 bash -ec '"$exe" "$1" > "$1.csv"' _
cd "$OLDPWD"
python3 compare/signed33.py "$dir" "${extras[@]}"
