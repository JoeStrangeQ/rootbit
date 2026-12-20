# Reproduce the 0.9 suite

Run from this directory with Python 3.10+, Bash and stable Rust. The replay bundle ELFs allow replay without installing the nine toolchains. Use an empty scratch directory for builds.

~~~sh
W=$(mktemp -d)
sha256sum -c SHA256SUMS
cargo +stable fetch --locked --manifest-path harness/Cargo.toml
python3 vectors.py > "$W/vectors.csv"
cmp vectors.csv "$W/vectors.csv"
bash run.sh "$W" rootbit assembly c rust pinocchio quasar lean typesol anchor v061 previous > "$W/replay.csv"
cmp results.csv "$W/replay.csv"
python3 report.py > "$W/report.md"
cmp REPORT.md "$W/report.md"
~~~

## Scope and controls

Each column in the [report](REPORT.md) covers eight separately loaded programs with four operations each. The [workloads](workloads.py) specify the expressions. Seven fixed input sets exercise each operation. The [reference](vectors.py) computes expected results using integer division. The [runner](harness/src/main.rs) simulates single-instruction signed transactions in LiteSVM 0.18.1 and checks the complete 16-byte post-state. CU is the runtime transaction measurement. The raw [CSV](results.csv) contains 2,016 successful calls across nine implementations and 448 more for the two earlier Rootbit backends. The previous baseline uses the version 5 token path retained from 0.6.

The program ID is 32 bytes of 42. A writable program-owned account contains little-endian u64 discriminator 42 and value v. The instruction contains one byte 1 followed by four little-endian u64 values for operation, x, y and z. Each operand is 1 through 10000 and v is 0 through 10000. Each simulation starts from its supplied state. The runner also requires failure for wrong owner, wrong discriminator, excessive v, wrong tag, operation 4, zero x, zero z and read-only state once per program per implementation. That gives 576 rejection tests plus 128 for the baselines. Failure codes may differ. Runtime rejection can satisfy a rejection check.

These are arithmetic, branching and state-update microbenchmarks. They share dispatch and validation costs. They do not measure independent applications, PDA searches, token transfers, CPIs, initialization, throughput or mainnet latency. Seven cases are distinct inputs, not statistical repetitions. Extra accounts, trailing data, malformed lengths and every possible branch are outside the equivalence check. Frameworks vary in validation and error behavior. One fixed program ID and bounded inputs favor specialization. Avoid extrapolating to all Solana workloads. The [integration suite](../bench/REPORT.md) covers PDAs and CPIs across all nine implementations.

## Build from source

Use the scratch directory above. The handwritten assembly uses an embedded Python assembler in hand.py with explicit registers, branches, arithmetic and memory offsets. Only instruction encoding and ELF packing are shared with Rootbit. The resulting hex listings are in src/*/hand.asm. The generator creates the other sources. The v061 directory contains the frozen Rootbit 0.6.1 builds shipped with 0.6.2. Use that earlier compiler to regenerate them. Both optimized C and Rust use raw input offsets and four word comparisons for the owner. Anchor uses Accounts validation and exit with a custom dispatcher. Pinocchio uses its lazy entrypoint. Quasar uses its program macro. TypeSOL uses its compiler-generated C and the common external sBPFv3 linker. Lean-SVM uses compileEntrypoint. No formal verification is claimed.

~~~sh
python3 generate.py
python3 hand.py
bash root.sh "$W"
~~~

For Rust use the [platform tools](../bench/REPRODUCE.md) v1.57 with the 1.95.0-sbpf-solana-v1.57 toolchain. The scripts overwrite scratch sources only.

~~~sh
cp -r ../bench/rust "$W/rsbuild"
git clone https://github.com/blueshift-gg/quasar.git "$W/quasar"
git -C "$W/quasar" checkout b0de7db4cd271654a2dcf78807dd865e98e0b339
mkdir -p "$W/qbuild/src"
cp src/templates/Cargo.* "$W/qbuild/"
cp src/templates/quasar.rs "$W/qbuild/src/lib.rs"
for pkg in rsbuild qbuild; do
  cargo +stable fetch --locked --manifest-path "$W/$pkg/Cargo.toml"
done
for impl in rust pinocchio anchor quasar; do bash rust.sh "$W" "$impl"; done
~~~

Use Lean 4.36.0, Node.js, npm, platform tools v1.57 LLVM and Solana 1.18.26 SDK C headers. Override LLVM and SBF_INCLUDE in the environment when necessary.

~~~sh
git clone https://github.com/aeyakovenko/lean-svm.git "$W/lean-source"
git -C "$W/lean-source" checkout 5b2e20c21a541cbc9bd908e2ec41543d656b4dc7
mkdir -p "$W/lean/app" "$W/tscli"
cp -r "$W/lean-source/LeanSVM" "$W/lean-source/lean-toolchain" ../bench/lean/lakefile.toml src/*.lean "$W/lean/app/"
(
  cd "$W/lean/app"
  lake build LeanSVM.Compiler.Driver LeanSVM.CPI
  export LEAN_PATH="$PWD/.lake/build/lib/lean:$PWD"
  lean -o Kernels.olean Kernels.lean
  lean --run EmitK.lean
)
npm install --prefix "$W/tscli" --ignore-scripts --no-audit --no-fund @typesol/cli@0.38.0
bash native.sh "$W"
sha256sum -c SHA256SUMS
~~~

Build paths and dependency versions may affect binary hashes. Replay the resulting ELFs and compare CU separately if hashes change.
