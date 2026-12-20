#!/bin/bash
set -eu
llvm=${LLVM:-$HOME/.cache/solana/v1.57/platform-tools/llvm}
inc=${SBF_INCLUDE:-$HOME/.local/share/solana/install/releases/1.18.26/solana-release/bin/sdk/sbf/c/inc}
"$llvm/bin/clang" -target sbpfv3 -mcpu=v3 -DSOL_SBFV2 -O3 -ffunction-sections -fdata-sections -fno-builtin -isystem "$inc" -I "$llvm/sbpfv3/include" -I "$TS_RUNTIME" -c "$1" -o "$2.o"
"$llvm/bin/ld.lld" -z notext -shared -Bsymbolic --entry entrypoint -T sbpf.ld --gc-sections --strip-all -L "$llvm/lib/sbpfv3" -o "$2.full" "$2.o" -lc
"$llvm/bin/llvm-objcopy" --strip-sections "$2.full" "$2"
