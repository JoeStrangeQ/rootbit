set -euo pipefail
w=$1
d=$2
node suite/ts.mjs "$w/tscli" "$d/src/full.ts"
platform=${PLATFORM_TOOLS:-$HOME/.cache/solana/v1.57/platform-tools}
llvm=$platform/llvm
for lang in typesol c;do
  source="$d/src/full.c"
  if [ "$lang" = typesol ];then source="$d/src/full.ts.c";fi
  dest=$d/bin/$lang/full.so
  "$llvm/bin/clang" -target sbpfv3 -mcpu=v3 -DSOL_SBFV2 -O3 -ffunction-sections -fdata-sections -fno-builtin -Wno-parentheses-equality -isystem "${SBF_INCLUDE:-$HOME/.local/share/solana/install/releases/1.18.26/solana-release/bin/sdk/sbf/c/inc}" -I "$llvm/sbpfv3/include" -I "$w/tscli/node_modules/@typesol/cli/runtime" -c "$source" -o "$dest.o"
  "$llvm/bin/ld.lld" --no-undefined -z notext -shared -Bsymbolic --entry entrypoint -T suite/sbpf.ld --gc-sections --strip-all -L "$llvm/lib/sbpfv3" -o "$dest.full" "$dest.o" -lc "$platform"/rust/lib/rustlib/sbpfv3-solana-solana/lib/libcompiler_builtins-*.rlib
  "$llvm/bin/llvm-objcopy" --strip-sections "$dest.full" "$dest"
done
