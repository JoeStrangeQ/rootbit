set -eu
cd "$(dirname "$0")"
python3 ../rootbit.py ../examples/v09/fee.root
cargo +stable test --locked >&2
cargo +stable run --locked -- catalog | diff -u catalog.csv -
cargo +stable run --manifest-path ../defi/harness/Cargo.toml --locked --example fee
