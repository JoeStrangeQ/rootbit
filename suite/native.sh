set -eu
W=$(realpath "$1")
export TS_RUNTIME=$W/tscli/node_modules/@typesol/cli/runtime
mkdir -p bin/{lean,c,typesol}
node ts.mjs "$W/tscli" src/*/program.ts
for p in src/*/program.ts; do
 g=$(basename "$(dirname "$p")")
 cp "$W/lean/app/$g.so" bin/lean/
 bash clang.sh "src/$g/program.c" "$W/c.so"
 cp "$W/c.so" bin/c/$g.so
 bash clang.sh "$p.c" "$W/ts.so"
 cp "$W/ts.so" bin/typesol/$g.so
done
