set -eu
cd "$(dirname "$0")"
cargo +stable run --locked --manifest-path harness/Cargo.toml --example differential -- "${1:-32}"
