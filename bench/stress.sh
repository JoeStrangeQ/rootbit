set -euo pipefail
cd "$(dirname "$0")"
cargo +stable build --locked --manifest-path harness/Cargo.toml
runner="${CARGO_TARGET_DIR:-$PWD/harness/target}/debug/rootbit-bench"
for imp in rootbit assembly c quasar typesol anchor pinocchio rust lean v061;do
 "$runner" "$imp" 16 vault | awk -v i="$imp" 'i=="rootbit" || NR>1'
done
