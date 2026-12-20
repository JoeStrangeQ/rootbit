set -eu
cd "$(dirname "$0")"
cargo +stable run --locked --manifest-path harness/Cargo.toml -- rootbit assembly c rust pinocchio quasar lean typesol anchor
