# Reproduce the measurements

Work from the bench directory. The private replay bundle includes all ELF files. To run the included binaries, install stable Rust with rustup, then run the following command. A first build may download locked dependencies.

```sh
bash run.sh > local.csv && diff -u results.csv local.csv
bash trace.sh
```

The script uses LiteSVM 0.18.1 locally. No RPC, external wallet, live tokens or network deployment is involved. The fixed private seeds are public test fixtures. Never fund them. The harness creates a fresh VM per implementation, workload and authority. No initialization transaction is included. To reproduce one configuration use `cargo +stable run --locked --manifest-path harness/Cargo.toml -- rootbit 9`.

## Rebuilding the binaries

- Rootbit uses Python 3.10+. Run the three example builds in the [compiler guide](../README.md) from the parent directory.
- For the three Rust builds run `bash rust/build.sh`. The script expects Solana platform-tools v1.57 and its registered Rust toolchain. All three use release optimization level 3, fat LTO, one codegen unit, overflow checks and the same section stripping. Each package builds separately to isolate Rust features. Cargo.lock records dependency versions.
- For Lean-SVM use Lean 4.36.0 and Lake. Use a minimal Lake project with the unmodified LeanSVM module directory from the pinned revision. The harness calls the upstream compileEntrypoint API. There is no claim of formal verification for these programs.

```sh
git clone https://github.com/aeyakovenko/lean-svm.git lean-source
git -C lean-source checkout 5b2e20c21a541cbc9bd908e2ec41543d656b4dc7
mkdir lean-build
cp -r lean-source/LeanSVM lean-source/lean-toolchain lean/lakefile.toml lean-build/
bash lean/build.sh lean-build
```

## Interpretation

The [workload contract](SPEC.md) fixes instruction bytes, account order, PDA seeds and success conditions. The [runner](harness/src/main.rs) checks the counter and balance changes and checks rejected calls leave the tracked accounts unchanged. One rejection explicitly requires a downstream Token invocation. Error numbers and instruction ordering can differ. These are behavioral checks on selected fixtures, not a proof of equivalence.

A single instruction runs per measured transaction. We read compute_units_consumed from transaction metadata including downstream program execution. Account setup and negative tests are excluded from the compute tables. File sizes include every ELF header and data segment. The authority changes by deterministic keypair seed. Bump search can take a different number of attempts, so always compare the same seed and operation. Programs use the classic Token program included with the locked LiteSVM build.

The Anchor implementation uses anchor-lang 1.2.2 account validation, PDA constraints, manual dispatch and SDK invoke_signed. It omits the standard #[program] dispatcher, IDL generation and anchor-spl. Pinocchio 0.11.2 uses the lazy entrypoint and checked CPI API. Optimized Rust uses raw aligned loader offsets and direct syscalls. They share checked arithmetic and token validation helpers. Rootbit emits its own ELF. Lean-SVM uses its input parser, PDA syscall and C CPI helpers. Results apply to these implementations and toolchains. No latency, fee or production safety conclusions follow from this test.

The v05 directory holds the archived baseline. To rebuild it, use the same Rootbit command with --no-opt and direct the output to bin/v05. The trace script regenerates profiles.json and REPORT.md. Run without inherited SBF_TRACE_DIR or ROOTBIT_PROFILE variables. Profile counts use LiteSVM register tracing and whole-transaction CU from simulation metadata.

## Version 0.7 additional runs

From bench, run these before regenerating reports. The three-authority single-instruction run, atomic transactions and low-bump stress run are separate datasets. The example fallback searches sequential deterministic vault fixtures for a bump below 250.

~~~sh
bash atomic.sh > local-atomic.csv && diff -u atomic.csv local-atomic.csv
bash stress.sh > local-stress.csv && diff -u fallback.csv local-stress.csv
cargo +stable run --locked --manifest-path harness/Cargo.toml --example fallback
python3 report.py
~~~

The atomic test builds transactions with two or three top-level instructions. It checks every relevant token balance, both program values and the number of SPL invocations. The rejected third instruction must fail at index 2 and leave all six tracked accounts identical to their starting states.

The [suite setup](../suite/README.md) prepares the scratch directory W, including qbuild and tscli. With those dependencies available, rebuild the four additional implementations from this directory.

~~~sh
cd extended
python3 assembly.py
bash c.sh "$W"
bash quasar.sh "$W"
python3 typesol.py
bash typesol.sh "$W"
~~~

Handwritten assembly uses the same instruction encoder as Rootbit with independent register, memory and control-flow choices. C uses Solana SDK headers and inline syscall bindings. Quasar uses AccountView, its PDA helper, CpiCall and manual dispatch. TypeSOL generates C from the checked-in TypeScript. A C adapter enforces exact account count and binds the curve-validation syscall to its sBPFv3 number. It uses the same external compiler and linker as the microbenchmarks. The generated TypeSOL decoder can accept trailing bytes and token variants beyond the tested contract. The tests do not establish equivalence for arbitrary malformed input or all token variants. Rootbit 0.6.1 binaries are preserved in bin/v061 for comparison.

The new PDA search affects both CU and file size. Comparisons include differences in search strategy, account parsing, validation, dispatch, CPI overhead and downstream token execution. They do not isolate language overhead. No timings, RPC calls or mainnet fee estimates are included.
