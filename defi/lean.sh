set -eu
here=$PWD
mkdir -p bin/lean
cp src/*.lean "$1/lean/app/"
cd "$1/lean/app"
export PATH=$PWD/../full/lean-4.36.0-linux/bin:$PATH LEAN_PATH=$PWD/.lake/build/lib/lean:$PWD LEAN_NUM_THREADS=2
lean -o Kernels.olean Kernels.lean
lean --run EmitK.lean
cp amm.so staking.so lending.so book.so "$here/bin/lean/"
