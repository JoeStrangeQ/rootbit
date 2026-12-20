# Replaying the Rootbit 2.5 comparisons

[Dashboard](https://rootbit.org/) · [Results](REPORT.md) · [Observations](results.csv.gz) · [Input and ELF hashes](inputs.sha256)

All measurements are local LiteSVM 0.18.1 simulations. Each invocation starts from its supplied state. The harness checks every output byte before logging transaction CU. Signature verification is disabled for randomized simulations, with account signer flags retained. No signing cost, network timing or throughput is measured. P95 uses nearest rank. Sizes are whole ELF files, averaged over modules for the overview. The data contains 5,580,000 successful simulations including two additional Rootbit controls.

See the [Crust and Sated replay](community/README.md) for the separate eight-operation comparison.

## Comparisons

1. **Native layouts** (3,200,000 calls). The [32 expressions](../suite/workloads.py) share eight dispatchers per implementation. Seed 250032 samples x, y, z uniformly from 1–10,000 and v from 0–10,000. Expected values use Python integers and floor division. Each module must also reject the eight malformed cases described in the [original suite](../suite/README.md). The eight historical competitors use the exact binaries identified by the original manifest. The compact build uses `--compact-errors`. Built-in failures share status 1 and repeated success tails can share instructions. Explicit custom codes remain separate. The handwritten program also has a single failure status. All nine competitor binaries and the original seeds are unchanged from 1.7. A further 32,000 calls use the default Rootbit compiler with distinct error codes. Both tabs share the same nine competitor observations.
2. **Matched accounts** (320,000 additional calls). The experimental Rattle backend requires signed state and a whole-word tag. We recompiled Rootbit with both requirements, reusing Rattle observations. Both receive 40 instruction bytes and a 16-byte account. This isolates some ABI cost. Layout validation, error codes and overflow lowering can still differ.
3. **Financial calculations** (200,000 calls). [Rootbit](kernels.root) and the [reference Rattle program](https://github.com/Lean-Client/lean-rattle/blob/d9db05979dbe443e50ad96aaa45c0f5a1b36365a/kernels.rt) receive identical ten-word instructions and must replace all six output words. Seed 250010 generates 10,000 distinct successful inputs for each of the first ten instructions using the upstream Python oracle. This is a fresh bounded sample, different from the project's 64-sample medians. See [exact ranges](decisions.py). Rattle's 18,104-byte ELF matches its published SHA-256. It includes four additional validator calculations, u128 intermediates and a broader input domain. This Rootbit program retains checked u64 intermediates, limits purchase budgets to one billion, and implements constant and linear schedules only. The purchase inverse splits the numerator into base-one-million limbs to avoid overflow. These results only describe the tested inputs. They do not establish interchangeable programs or equivalent rejection behavior.

4. **Financial and validator calculations** (1,540,000 calls). [The wide program](full.root) uses checked u128 intermediates and supports the full purchase cap and all three schedule modes. [Seeds 290000 + 100 × opcode + batch](full.py) alternates 5,000 upstream synthetic samples and 5,000 draws from broader ranges per instruction, including full-width u64 values. Rejection sampling keeps 10,000 unique oracle successes per instruction. These are sampled domains, not exhaustive coverage or rejection equivalence. All eleven programs had to match all six oracle words. The Rattle binary is identical across financial studies. Rootbit uses the compact flag for both. All eleven expanded ELFs expose the same 14 operations. Each operation uses ten batches numbered 0 through 9. The budget and priority calculations implement the reference word wrapping and saturation rules. The payload uses 80 instruction bytes and 48 output bytes plus framework tags described below. The combined mean includes the four new operations so it cannot measure speedup over 1.9.

### Reading the eleven-way comparison

The [ports](ports/) use the formulas from the decoded Rootbit workload. Rust, Pinocchio, Anchor and Quasar compile the same checked Rust arithmetic with separate entry points. C uses overflow builtins and wide compiler support. TypeSOL uses its mulDiv primitives. Lean-SVM uses LeanSVM.Math. The assembly port uses a handwritten register and stack convention, schoolbook products and restoring division. Its expressions and branch layout are expanded mechanically. It represents one assembly implementation, without per-operation hand tuning. The micro suite retains its separate handwritten assembly.

Each participant executes its own linked program in LiteSVM. These are generated ports, not eight independently designed reference algorithms. Rattle retains the pinned upstream ELF. Sated is an independent implementation from [TheTradoor](https://github.com/TheTradoor/Sated/blob/6dd8765/docs/sbpf.md). The [build script](sated.sh) checks the archive and the ELF. Use Python 3.12 and Anza platform-tools 1.57. The checked state starts as 48 bytes of 0xff. Anchor adds an eight-byte account discriminator. Quasar and TypeSOL add that discriminator and a one-byte instruction tag. The harness verifies these bytes as well. Differences in validation, dispatch, errors and wide arithmetic contribute to measured CU.

Rootbit moves a terminal, straight-line case ahead of the main decision chain. On these 140,000 inputs, the compact v2.4 binary averaged 238.316 CU and v2.5 averaged 237.245 CU. All 10,000 Vault Coverage cases saved 15 CU. Costs were unchanged for the other 130,000. The ELF grew from 10,216 to 10,248 bytes. The [14-operation table](REPORT.md#14-financial-and-validator-calculations) excludes CPIs. To reproduce the control, compile the v2.4.0 checkout with compact errors, replace only bin/rootbit/full.so in a scratch copy of the replay directory and run `target/release/decisions --full rootbit` against the same full.csv.

The [settlement study](../integrated/random/REPORT.md) is separate. The pinned Rattle backend lacks the required multi-account CPI support. No estimated settlement scores are used.

## Verification scope

[prove.sh](prove.sh) adds a discriminator-preservation invariant to all eight Rootbit modules in both layouts. Z3 4.13.4 proved it on accepting IR paths for all 16 builds. Their ELFs matched the measured bytes. The separate branch validator proved agreement on acceptance and final scalar state between each IR and its linked ELF before and after late optimization for the compact and signed builds, assuming a valid fixed account ABI. See [proof summaries](equivalence.json). Neither proof establishes that the business formula is correct. The [upstream proofs](https://github.com/Lean-Client/lean-rattle/tree/d9db05979dbe443e50ad96aaa45c0f5a1b36365a/proof) concern mathematical models. We did not prove the Rattle modules or the bounded decision ELF. See [the separate conditional verification of all 14 expanded arms](../verified/README.md#financial-dispatch-in-20). A proof count would compare different guarantees.

## Wide arithmetic checks

Run `bash compare/wide.sh "$W"` after preparing Cargo below. The independent LiteSVM harness checks 1,000 cases per operator against Rust checked u128, including fixed boundaries and seeded random inputs. The 9,000 checks yielded 7,253 successes and 1,747 expected rejections. They are separate from the ten-way performance ranking. See [harness](../suite/harness/src/bin/wide.rs).

## Reproduction

Run from the repository root. Python 3.11+ can regenerate the dashboard data and report from the archived CSV without a compiler.

~~~sh
python3 compare/report.py
git diff --exit-code -- compare/REPORT.md docs/comparison.js
~~~

For a fresh VM run, keep the Rust, Quasar, TypeSOL and Lean builds in the same scratch directory passed as the third argument to replay.sh. To prepare these dependencies, rebuild the eight external implementations using the [suite instructions](../suite/README.md). Prepare the [pinned Rattle toolchain](https://github.com/Lean-Client/lean-rattle/blob/d9db05979dbe443e50ad96aaa45c0f5a1b36365a/backend/README.md#setup) with platform-tools v1.57 in a disposable development environment. The study uses the upstream experiment's unofficial compiler snapshot. Never run that executable directly on a trusted host. Our frontend ran inside isolated Linux namespaces with no network, read-only compiler and source mounts and temporary storage. The local tooling substituted an equivalent SHA-256 file read for Python 3.10. The standard replay uses upstream Docker isolation. Compare all hashes before interpreting results.

~~~sh
python3 -m pip install '.[verify]'
cargo +stable fetch --locked --manifest-path suite/harness/Cargo.toml
W=$(mktemp -d)
git clone https://github.com/Lean-Client/lean-rattle "$W/lean-rattle"
git -C "$W/lean-rattle" checkout d9db05979dbe443e50ad96aaa45c0f5a1b36365a
# Set RATTLE_ROOT, RATTLE_BIN and PLATFORM_TOOLS per the linked setup.
bash compare/replay.sh "$W/replay" "$W/lean-rattle" "$W"
~~~

The script checks the input manifests and compares each raw observation. A changed binary hash requires a separate study.

## Public CI

[GitHub Actions](https://github.com/SrMessiSOL/rootbit/actions/workflows/benchmarks.yml) checks the manifest, regenerates the dashboard data, rebuilds the wide ELF, checks the proofs and tests the generated client on every push to main. To rebuild external programs select **Run workflow** and enable **full**. This invokes [rebuild.sh](rebuild.sh) on a fresh Linux runner and checks every binary hash before comparing 5,580,000 recorded rows. Allow additional time for compiler and Cargo downloads. The full run depends on external package hosts and the pinned unofficial Rattle snapshot. Only the upstream restricted Docker runner executes that compiler. No wallet or RPC is needed.

The Anchor build remaps Cargo registry source paths to /build/cargo/registry/src. This makes embedded diagnostic strings independent of the build account. The historical Anchor hashes used the original paths.

The [combined finance checks](../verified/README.md#combined-checks-in-22) bind dispatch, local helper checks and arithmetic obligations to the reported build.

See the [extended v2.5 results](EXTENDED_RESULTS.md) for new samples and the short-power development comparison.
