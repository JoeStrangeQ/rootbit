#!/usr/bin/env bash
# Run from the Rootbit checkout with the 2.6 finance replay, pinned Crust checkout and a new output directory.
set -euo pipefail
source_dir=$(realpath "${1:?prepared Rootbit replay}")
crust=$(realpath "${2:?Crust checkout}")
mkdir "${3:?new scratch directory}"
out=$(realpath "$3")
test "$(git -C "$crust" rev-parse HEAD)" = 98afa78de1ab010acda1f068feac1ae990b8c611
test -z "$(git -C "$crust" status --porcelain)"
exe="${CARGO_TARGET_DIR:-$source_dir/target}/release/decisions"
exe=$(realpath "$exe")
mkdir -p "$out"/{wide,six,base,fast}/bin/{rootbit,c,sated}
cp "$source_dir/full.csv" "$out/base/"
cp "$source_dir/bin/sated/full.so" "$out/base/bin/sated/"
python3 rootbit.py --compact-errors compare/full.root -o "$out/base/bin/rootbit/full.so"
cp "$out/base/full.csv" "$out/fast/"
awk -F, '$2>=9' "$out/base/full.csv" > "$out/six/full.csv"
awk -F, '$2<=2' "$out/base/full.csv" > "$out/wide/full.csv"
(cd "$crust" && python3.12 - "$out" <<'PY'
from compiler.sbpf_finance import compile_finance
from compiler.sbpf_finance_wide import compile_finance_wide
from pathlib import Path
import sys
for group,suffix,build in [('six','',compile_finance),('wide','_wide',compile_finance_wide)]:
    src=Path('native/examples/finance'+suffix+'.crust').read_text()
    (Path(sys.argv[1])/group/'bin/rootbit/full.so').write_bytes(build(src))
PY
)
python3 compare/community/subsets.py "$out"
# Temporary harness slots preserve the exact layout and Crust receipt labels.
for group in wide six fast; do
    src="$out/$group.root"
    flags=()
    if [ "$group" = fast ]; then src=compare/full.root; flags=(--no-fast-returns --no-specialize); fi
    python3 rootbit.py "${flags[@]}" --compact-errors "$src" -o "$out/$group/bin/c/full.so"
    (cd "$out/$group"; "$exe" --full c >trial.csv)
done
for group in wide six base; do
    (cd "$out/$group"; "$exe" --full rootbit >native.csv)
done
(cd "$out/base"; "$exe" --full sated >sated.csv)
(cd "$out"; sha256sum -c "$OLDPWD/compare/community/inputs.sha256")
python3 compare/community/report.py "$out"
