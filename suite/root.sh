set -eu
mkdir -p bin/{rootbit,previous}
for p in src/*/program.root; do
 g=$(basename "$(dirname "$p")")
 python3 ../rootbit.py "$p" --emit rbb
 python3 ../rootbit.py "${p%.root}.rbb" -o bin/rootbit/$g.so
 python3 ../rootbit.py "$p" -o "$1/source.so"
 cmp "$1/source.so" bin/rootbit/$g.so
 PYTHONPATH=.. python3 -c 'from rb.compiler import compile_program; from rb.codec import encode; import sys;open(sys.argv[2],"wb").write(compile_program(encode(open(sys.argv[1]).read()))[0])' "$p" bin/previous/$g.so
done
