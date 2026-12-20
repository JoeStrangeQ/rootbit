set -eu
W=$(realpath "$1")
export TS_RUNTIME=$W/tscli/node_modules/@typesol/cli/runtime
k=42
for g in counter vault escrow;do
 { echo "#define KIND $k"; cat program.c; } > "$W/ext.c"
 (cd ../../suite && bash clang.sh "$W/ext.c" "$W/ext.so")
 cp "$W/ext.so" ../bin/c/$g.so
 k=$((k+1))
done
