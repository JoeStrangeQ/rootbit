set -eu
cd "$(dirname "$0")/../suite"
export TS_RUNTIME="$PWD"
tmp=$(mktemp -d)
bash clang.sh ../defi/router.c "$tmp/router.so"
cp "$tmp/router.so" ../defi/router.so
