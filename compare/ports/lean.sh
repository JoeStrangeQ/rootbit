set -eu
cp "$2/src/Finance.lean" compare/ports/EmitFinance.lean "$1/lean/app/"
cd "$1/lean/app"
lake build LeanSVM.Math
export LEAN_PATH="$PWD/.lake/build/lib/lean:$PWD"
lean -s 65536 -o Finance.olean Finance.lean
lean -s 65536 --run EmitFinance.lean
cp full.so "$2/bin/lean/"
