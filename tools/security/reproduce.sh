#!/bin/bash
# Trusted source trees only. Caller provides a fresh output path.
set -euo pipefail
export LC_ALL=C.UTF-8 TZ=UTC PYTHONDONTWRITEBYTECODE=1
mkdir "$1"
out=$(realpath "$1")
sha256sum --quiet -c SHA256SUMS
python3 -ESB tools/playground.py --output "$out/compiler.zip"
cmp docs/compiler.zip "$out/compiler.zip"
python3 -ESB rootbit.py --compact-errors compare/full.root -o "$out/full.so"
awk '$2=="bin/rootbit/full.so" {print $1"  full.so"; n++} END {exit n!=1}' compare/inputs.sha256 > "$out/expected"
(
 cd "$out"
 sha256sum -c expected
 unlink expected
 sha256sum compiler.zip full.so > SHA256SUMS
)
