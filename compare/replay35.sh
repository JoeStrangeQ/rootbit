#!/usr/bin/env bash
# Run at the repository root using the pinned finance artifacts.
set -euo pipefail
data=$(realpath "${1:?prepared v2.6 comparison directory}")
oracle=$(realpath "${2:?Lean-Rattle checkout}")
crust=$(realpath "${3:?Crust finance ELF}")
out=$(realpath -m "${4:?new output directory}")
repo=$PWD
mkdir "$out"
target=$(realpath -m "${CARGO_TARGET_DIR:-$repo/suite/harness/target}")
cargo build --release --locked --offline --manifest-path suite/harness/Cargo.toml --target-dir "$target" --bin decisions --bin rejections
runner=$target/release/decisions
cp -r "$data/bin" "$out/"
(cd "$out"; grep -E ' bin/[^/]+/(full|kernels).so$' "$repo/compare/inputs.sha256" | sha256sum --quiet -c -)
python3 compare/full.py "$oracle" --joint 350035 > "$out/full.csv"
python3 compare/reject35.py "$oracle" "$out/full.csv" 350036 > "$out/bad.csv"
mkdir -p "$out"/{baseline,crust}/bin/rootbit
cp "$crust" "$out/crust/bin/rootbit/full.so"
python3 rootbit.py --compact-errors --fused compare/full.root -o "$out/baseline/bin/rootbit/full.so"
(cd "$out"; grep -E ' (crust/)?bin/rootbit/full.so$' "$repo/compare/fused34.sha256" | sed 's|  bin/|  baseline/bin/|' | sha256sum -c -)
python3 rootbit.py --compact-errors --range-opt compare/full.root -o "$out/bin/rootbit/full.so"
for side in baseline crust; do
    cp "$out/full.csv" "$out/$side/"
    (cd "$out/$side"; "$runner" --full rootbit >native.csv)
done
for impl in rootbit sated rattle c rust anchor pinocchio quasar typesol lean assembly; do
    (cd "$out"; "$runner" --full "$impl" > "$impl.csv")
done
"$target/release/rejections" "$out/baseline/bin/rootbit/full.so" "$out/bad.csv" > "$out/badbase.csv"
"$target/release/rejections" "$out/bin/rootbit/full.so" "$out/bad.csv" > "$out/reject.csv"
python3 compare/report35.py "$out" > "$out/report.json"
cmp "$out/report.json" compare/range35.json
