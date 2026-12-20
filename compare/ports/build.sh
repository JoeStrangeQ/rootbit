#!/usr/bin/env bash
# Prerequisites are the same scratch toolchains used by the micro suite.
set -euo pipefail
w=$(realpath "$1")
d=$(realpath "$2")
python3 compare/ports/generate.py "$d/src"
python3 compare/ports/high.py "$d/src"
python3 compare/ports/assembly.py "$d"
bash compare/ports/rust.sh "$w" "$d"
bash compare/ports/clang.sh "$w" "$d"
bash compare/ports/lean.sh "$w" "$d"
