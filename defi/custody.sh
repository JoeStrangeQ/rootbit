set -eu
cd "$(dirname "$0")"
cargo +stable run --locked --manifest-path harness/Cargo.toml --example custody -- rootbit assembly c rust pinocchio quasar lean typesol anchor
