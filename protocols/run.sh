set -eu
cd "$(dirname "$0")"
bash build.sh >&2
cargo +stable run --locked --manifest-path ../defi/harness/Cargo.toml --example protocols
