#!/usr/bin/env bash
# DATA is the prepared 2.6 replay with the pinned binaries.
set -euo pipefail
repo=$PWD
data=$(realpath "$1")
out=$(realpath "$2")
runner="${CARGO_TARGET_DIR:-$data/target}/release/decisions"
mkdir -p "$out"/{wide,six}/bin/rootbit
cp -r "$data/bin" "$out/"
(cd "$out"; grep -E ' bin/[^/]+/(full|kernels).so$' "$repo/compare/inputs.sha256" | sha256sum --quiet -c -)
python3 compare/full.py "$3" --v31 > "$out/full.csv"
cp "$4"/wide/bin/rootbit/full.so "$out"/wide/bin/rootbit/
cp "$4"/six/bin/rootbit/full.so "$out"/six/bin/rootbit/
mkdir -p "$out/crust/bin/rootbit"
(cd "$5"; python3.12 -m crustcli compile native/examples/finance_amm.crust --target sbpf-finance-full --out "$out/crust/bin/rootbit/full.so")
cp "$out/full.csv" "$out/crust/"
(cd "$out/crust"; echo "b7cb6b158144b1ee0d9aa1c3425e6343d69e56125fb53b55f61df22e529cd3d1  bin/rootbit/full.so" | sha256sum -c -; "$runner" --full rootbit >native.csv)
cd "$out"
grep -E ' (wide|six)/bin/rootbit/full.so$' "$repo/compare/community/inputs.sha256" | sha256sum --quiet -c -
awk -F, '$2<=2' full.csv > wide/full.csv
awk -F, '$2>=9' full.csv > six/full.csv
for g in wide six;do (cd "$g"; "$runner" --full rootbit >native.csv);done
for impl in sated rattle c rust anchor pinocchio quasar typesol lean assembly;do
    "$runner" --full "$impl" > "$impl.csv"
done
cd "$repo"
mkdir -p "$out/control/bin/rootbit"
cp "$out/full.csv" "$out/control/"
python3 rootbit.py --compact-errors --global-alloc compare/full.root -o "$out/control/bin/rootbit/full.so"
python3 rootbit.py --compact-errors --tuned compare/full.root -o "$out/bin/rootbit/full.so"
(cd "$out/control"; "$runner" --full rootbit >control.csv)
(cd "$out"; "$runner" --full rootbit >rootbit.csv; "$runner" --full rootbit --reject >/dev/null)
python3 compare/extended.py finance "$out" > "$out/finance.json"
python3 compare/report31.py "$out"
