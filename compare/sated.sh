#!/usr/bin/env bash
set -euo pipefail
dest=$(realpath "${1:?benchmark directory}")/bin/sated
mkdir -p "$dest"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl -fsSL --retry 3 https://codeload.github.com/TheTradoor/Sated/tar.gz/6dd8765 -o "$tmp/source.tgz"
echo "df490f9ffc60cc6e7d43139c1fcb3d2e34f2203ef9768b701ed8a9b1b713fa71  $tmp/source.tgz" | sha256sum -c -
tar -xzf "$tmp/source.tgz" --strip-components=1 -C "$tmp"
export SATED_PLATFORM_TOOLS="${PLATFORM_TOOLS:-$HOME/.cache/solana/v1.57/platform-tools}"
cd "$tmp"
python3.12 -m sated build examples/solana/finance.sated dispatch --target sbpf -o "$dest/full.so"
echo "1c705b517130a3d4b3bfa522814f0aaa5b778dfd1adf72c71c1a6f70f6ebaaed  $dest/full.so" | sha256sum -c -
