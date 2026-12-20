set -eu
export CARGO_TARGET_DIR=$(realpath "$1")/vm-target
cargo +stable run --offline --locked --manifest-path ../harness/Cargo.toml -- "$2" 9
