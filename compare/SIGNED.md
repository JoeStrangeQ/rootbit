# Signed checks across existing suite adapters

The question is whether the same request produces the specified state under
two account conventions. Cost is a separate question. Keep the original
[suite](../suite/README.md), [vectors](../suite/vectors.csv), [Lean sources](../suite/src/Kernels.lean)
and [Rattle ports](rattle/). The existing [Rust harness](../suite/harness/src/main.rs)
remains the bulk measurement tool.

## Contract before measurement

For each of eight kernels, four operations and seven existing inputs per
operation, expect the entire account to match the fixture (tag 42, new value,
unchanged metadata). Opcode 4 must produce a custom program rejection with
no committed state change. Exact custom code equality is outside this test.
Each transaction starts from a reset account. The payer covers fees separately.

| Adapter | Instruction | Required signatures |
| --- | --- | --- |
| Rootbit native and Lean-SVM | u8 tag and four u64 values | payer |
| Rootbit adapted and experimental Rattle MIR backend | five u64 values | payer and state |

Both use a 16-byte writable state. The second Rootbit source follows the
existing [replay conversion](replay.sh). A different signer requirement is
a policy difference even if the output bytes agree. Neither adapter claims
general interchangeability. These formulas and vectors share ancestry, so
agreement may reproduce a shared specification error.

## Reproduce

Use Python 3.13 with solders 0.29.0 and rustc on PATH from the repo root.
Use only trusted artifacts. The local command checks Rust host formulas and
signed Rootbit transactions for both layouts, with optimization on and off.

```sh
python compare/signed_replay.py
python compare/signed_replay.py --external /path/to/replay-bundle
```

The second command additionally requires all eight bin/lean/*.so and eight
bin/rattle/*.so matching [the pinned hashes](inputs.sha256). It fails on
missing or changed files. Only use output from a successful exit. This
checkout has source but does not ship these binaries. The initial local run
checked 232 Rust host outcomes and 928 signed Rootbit transactions. External
execution remains pending. Rust host checks cover math only.

## Evidence to keep separate

- [Historical results](results.csv.gz) cover simulations with signature
  verification disabled. Restrict to the eight groups in suite/workloads.py,
  join by group, operation and case, reject duplicates and require identical
  key sets. For each implementation report the median, nearest-rank p95
  and maximum over the 320,000 successful observations. Never pool incompatible
  layouts or reuse those values as current compiler measurements.
- Record exact errors, failed instruction index, state bytes, owner, lamports
  and signer/writable roles before promoting a test to ABI equivalence.
  Extend the signed lifecycle tests with independently authored fixtures.
- [Lean-SVM](https://github.com/aeyakovenko/lean-svm) provides an executable
  model. State the theorem, assumptions and unverified translation steps.
  [Rattle](https://github.com/anthropics/rattle) describes proof obligations.
  The [experimental backend](https://github.com/Lean-Client/lean-rattle)
  has its own limits. An upstream proof does not certify Rootbit output.
- For compiler diagnostics adopt small accepted/rejected source pairs as
  in [Rust UI tests](https://rustc-dev-guide.rust-lang.org/tests/ui.html).
  Use [Mollusk](https://solana.com/developers/docs/programs/testing/mollusk)
  for instruction checks and LiteSVM for signed multi-instruction sequences.
