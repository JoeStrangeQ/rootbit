# Two Linux compiler paths

The x86-64 bundle contains two command-line programs.

* **rootbit** is the full optimized compiler in an isolated launcher. It bundles CPython 3.10, selected runtime modules and the zipapp. It needs no Python installation. Keep the directory together. The bundle targets Linux x86-64 with glibc and Ubuntu 22.04-compatible system libraries.
* **rootbit-native** is a separate C++17 compiler with no Python runtime. Run rootbit-native input.root -o output.so. It accepts one fixed mutable owned account with u64 fields, optional signer, u8/u64 inputs, local numbers, checked arithmetic, comparisons, if/else, require and accept. It emits raw sBPFv3 ELFs. It does not yet support IR input, modules, aggregate syntax, PDA/CPI, the extension APIs, profiles or optimized code generation. Its error codes differ.

Run bash native/build.sh to compile the native backend and the 12 source fixtures. Run bash native/bundle.sh on Ubuntu with the CPython 3.10 runtime to assemble the full Linux distribution. Replay native outputs from defi with cargo +stable run --locked --manifest-path harness/Cargo.toml -- native and from suite with bash run.sh "$W" native.

The native prototype passed all 45 [DeFi calls](defi.csv) and 224 [microbenchmark calls](suite.csv) and associated negative checks. It averaged 98.87 CU and 73.59 CU respectively. The nine-way performance tables use the full optimized compiler. They do not report the prototype as the optimized backend.
