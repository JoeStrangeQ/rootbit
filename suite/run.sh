set -eu
CARGO_TARGET_DIR=$(realpath "$1")/vm-target
export CARGO_TARGET_DIR
shift
cargo +stable run --offline --locked --manifest-path harness/Cargo.toml -- "$@"
