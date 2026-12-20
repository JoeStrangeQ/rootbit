set -eu
W=$(realpath "$1")
export TS_RUNTIME=$W/tscli/node_modules/@typesol/cli/runtime
node ../../suite/ts.mjs "$W/tscli" *.ts
for g in counter vault escrow;do
 count=5; if [ "$g" = counter ]; then count=2; fi
 cat > "$W/strict.c" <<END
#define entrypoint generated
#include "$PWD/$g.ts.c"
#undef entrypoint
uint64_t sol_curve_validate_point(uint64_t id,const uint8_t* p,uint8_t* r){
 return ((uint64_t(*)(uint64_t,const uint8_t*,uint8_t*))2854619082ULL)(id,p,r);
}
uint64_t entrypoint(const uint8_t *input){
 if (*(const uint64_t*)input != $count) return 1;
 return generated(input);
}
END
 (cd ../../suite && bash clang.sh "$W/strict.c" "$W/strict.so")
 cp "$W/strict.so" ../bin/typesol/$g.so
done
