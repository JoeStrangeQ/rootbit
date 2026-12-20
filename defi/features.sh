set -eu
cd "$(dirname "$0")"
for p in ../examples/v08/*.root;do python3 ../rootbit.py "$p";done
cargo +stable run --locked --manifest-path harness/Cargo.toml --example features
