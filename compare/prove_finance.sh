#!/usr/bin/env bash
set -euo pipefail
export ELF="$(realpath "$1")"
export PROOFS="$(mktemp -d)"
trap 'rm -rf "$PROOFS"' EXIT
seq 1 14 | xargs -P "${JOBS:-2}" -I@ bash -ec 'python3 compare/verify_finance.py "$ELF" @ > "$PROOFS/@.json"'
python3 compare/collect.py "$PROOFS"
