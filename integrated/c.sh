set -eu
cd "$(dirname "$0")"
here=$PWD
mkdir -p bin/c
tmp=$(mktemp -d)
export TS_RUNTIME=$PWD
mode=0
for g in swap stake repay fill;do
 mode=$((mode+1))
 { echo "#define MODE $mode"; cat market.c; } > "$tmp/in.c"
 (cd ../suite; bash clang.sh "$tmp/in.c" "$tmp/out.so")
 cp "$tmp/out.so" bin/c/$g.so
done
