set -eu
cd "$(dirname "$0")"
here=$PWD
mkdir -p bin/lean
tmp=$(mktemp -d)
cp *.lean "$tmp"
export PATH=$1/lean/full/lean-4.36.0-linux/bin:$PATH LEAN_PATH=$tmp:$1/lean/app/.lake/build/lib/lean:$1/lean/app LEAN_NUM_THREADS=2
cd "$tmp"
lean -o Cases.olean Cases.lean
lean --run Emit.lean
cp *.so "$here/bin/lean/"
