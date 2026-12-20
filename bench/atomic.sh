set -eu
cd "$(dirname "$0")"
cargo +stable run --locked --manifest-path harness/Cargo.toml --example atomic -- rootbit assembly c rust anchor pinocchio quasar typesol lean v061
