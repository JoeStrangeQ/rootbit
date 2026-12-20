set -eu
W=$(realpath "$1")
export TS_RUNTIME=$W/tscli/node_modules/@typesol/cli/runtime
mkdir -p bin/{c,typesol,rootbit}
node ts.mjs "$W/tscli" src/*/program.ts
for p in src/*/program.ts;do
 g=$(basename "$(dirname "$p")")
 bash clang.sh "src/$g/program.c" "$W/c8.so"
 cp "$W/c8.so" bin/c/$g.so
 cat > "$W/strict8.c" <<END
#define entrypoint generated
#include "$PWD/$p.c"
#undef entrypoint
uint64_t entrypoint(const uint8_t *input){
 if (*(const uint64_t*)input!=1 || !input[9] || *(const uint64_t*)(input+88)!=40 || *(const uint64_t*)(input+10384)!=33) return 1;
 return generated(input);
}
END
 bash clang.sh "$W/strict8.c" "$W/ts8.so"
 cp "$W/ts8.so" bin/typesol/$g.so
 python3 ../rootbit.py src/$g/program.root -o bin/rootbit/$g.so
done
