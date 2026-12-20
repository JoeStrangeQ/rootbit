set -eu
cd "$(dirname "$0")"
if [ "$#" -eq 0 ];then set -- rootbit assembly c rust pinocchio quasar anchor typesol lean;fi
cargo +stable run --offline --locked --manifest-path ../defi/harness/Cargo.toml --example integrated -- "$@"
