set -eu
cd "$(dirname "$0")/.."
mkdir -p dist
g++ -O2 -std=c++17 -static-libgcc -static-libstdc++ native/rootbit.cpp -o dist/rootbit-native
for group in suite defi; do
 mkdir -p "$group/bin/native"
 for p in "$group"/src/*/program.root;do
   name=$(basename "$(dirname "$p")")
   dist/rootbit-native "$p" -o "$group/bin/native/$name.so"
 done
done
