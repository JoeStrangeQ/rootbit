#!/usr/bin/env bash
# From the repository root, after preparing the compiler and historical ELFs.
set -euo pipefail
export LC_ALL=C
repo=$PWD
D=$(realpath "${1:?scratch folder}")
R=$(realpath "${2:?lean-rattle checkout}")
test "$(git -C "$R" rev-parse HEAD)" = d9db05979dbe443e50ad96aaa45c0f5a1b36365a
mkdir -p "$D"/bin/{rattle,rootbit,matched,detailed} "$D"/fast
bash compare/sated.sh "$D"
python3 compare/generate.py
python3 compare/vectors.py > "$D/vectors.csv"
python3 compare/full.py "$R" > "$D/full.csv"
python3 compare/decisions.py "$R" > "$D/decisions.csv"
for impl in assembly c rust lean typesol pinocchio anchor quasar; do
    cp -r "suite/bin/$impl" "$D/bin/"
done
for src in suite/src/*/program.root; do
    g=$(basename "$(dirname "$src")")
    python3 rootbit.py "$src" -o "$D/bin/detailed/$g.so"
    python3 rootbit.py --compact-errors "$src" -o "$D/bin/rootbit/$g.so"
    sed 's/tag:u8/tag:u64/;s/account cell mut/account cell signer mut/' "$src" > "$D/$g.root"
    python3 rootbit.py --compact-errors "$D/$g.root" -o "$D/bin/matched/$g.so"
    "$R/rattle-sbf" build "$repo/compare/rattle/$g.rt" --stateful -o "$D/bin/rattle/$g.so"
done
"$R/rattle-sbf" build "$R/kernels.rt" -o "$D/bin/rattle/kernels.so"
bash compare/ports/build.sh "${3:-$D}" "$D"
python3 rootbit.py --compact-errors compare/full.root -o "$D/bin/rootbit/full.so"
python3 rootbit.py --compact-errors compare/kernels.root -o "$D/bin/rootbit/kernels.so"
bash compare/prove.sh "$D"
python3 compare/summarize.py "$D" | cmp - compare/equivalence.json
export CARGO_TARGET_DIR="$D/target"
cargo +stable build --release --locked --offline --manifest-path suite/harness/Cargo.toml
cd "$D"
sha256sum -c "$repo/compare/inputs.sha256"
export ROOTBIT_VECTORS="$D/vectors.csv"
for impl in rootbit matched detailed assembly c rust lean typesol pinocchio anchor quasar rattle; do
    target/release/rootbit-suite "$impl" > "fast/$impl.csv"
done
target/release/decisions --full > fast/full.csv
target/release/decisions --full rootbit --reject >/dev/null
target/release/decisions > fast/decisions.csv
{ head -1 fast/rootbit.csv; for f in fast/*.csv; do tail -n+2 "$f"; done; } > replay.csv
gzip -dc "$repo/compare/results.csv.gz" | cmp - replay.csv
