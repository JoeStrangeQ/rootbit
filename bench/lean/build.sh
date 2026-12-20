#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cd "$1"
export LEAN_NUM_THREADS=3
lake build LeanSVM.Compiler.Driver LeanSVM.CPI
cp "$here/"{Cases,Emit}.lean .
export LEAN_PATH="$PWD/.lake/build/lib/lean:$PWD"
lean -o Cases.olean Cases.lean
lean --run Emit.lean
mkdir -p "$here/../bin/lean"
cp counter.so vault.so escrow.so "$here/../bin/lean/"
