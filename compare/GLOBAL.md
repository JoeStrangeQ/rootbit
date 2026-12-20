# Rootbit 3.0 · register reuse across branches

[Shared results](GLOBAL_RESULTS.md) · [Full report](global-finance.json) · [Paired CU](global.csv.gz) · [Dashboard](https://rootbit.org/#full)

Build eligible fixed-layout arithmetic programs with `--compact-errors --global-alloc`. The default compiler preserves detailed errors. The new option includes adaptive lowering. A forward pass tracks equal values across registers and frame slots, retaining only agreements at branch joins. Backward liveness removes redundant copies and spills, accounting for call clobbers. On sBPF the pass can use immediate arithmetic, remove known-false branches and restrict the upper selector check to the rightmost interval. The paired arithmetic helper stays intact.

## Same inputs in LiteSVM

| Metric | 2.9 adaptive | 3.0 global |
|---|---:|---:|
| Mean CU | 217.226 | 207.283 |
| P95 CU | 483 | 473 |
| Maximum CU | 2,695 | 2,676 |
| ELF bytes | 10,944 | 10,024 |

The 11 full implementations each processed 140,000 accepted cases. Rootbit led all 14 operations on mean, P95 and maximum and used fewer CU on every matched case. The separate Crust comparison covers eight operations across two binaries. Rootbit leads Receipt Claim, ties Vault and trails on six. Receipt Claim costs one more CU than the control. Across the eight, Rootbit averages 72.390 versus 67.727 for Crust.

We reused pinned competitor binaries and remeasured them. Each selector uses 5,000 upstream inputs and 5,000 wider draws with seed 430000 + 100 × selector + batch. Development used the previous release vectors. The harness compares six output words. These synthetic decisions exclude CPIs, signatures and token transfers. See [method and port differences](README.md). The signed and micro studies retain their 2.6 data.

## Incremental checks

[Translation report](global-proof.json) covers Receipt Claim, Vesting, Vault Coverage and Block Admission on this linked binary. Run `python3 compare/proof30.py --arms 9` to check Vesting alone. Solver scopes isolate obligations and preserve learned facts within a selector. Congruent abstractions overapproximate nonlinear terms. Only an unsatisfiable counterexample query counts as proof. Vesting splits the zero multiplier from the remaining domain. Checks assume the [fixed ABI and local-call model](../verified/README.md). Other selectors have replay coverage. Broader verification including Leader Priority did not finish within the local time budget.

## Reproduction

Prepare the [baseline replay](README.md) and [Crust build](community/README.md). Set DATA to the baseline directory, RATTLE to the pinned lean-rattle checkout, and COMMUNITY to the prepared community output. Use a fresh scratch directory.

```bash
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay30.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/global.sha256")
git diff --exit-code -- compare/global* compare/GLOBAL_RESULTS.md docs/global.js
python3 compare/proof30.py | cmp - compare/global-proof.json
python3 -m unittest discover -s tests -p test_v30.py
```

For additional differential cases in LiteSVM, run the following from the checkout root after the replay.

```bash
mkdir "$OUT/edges"
ln -s "$OUT/bin" "$OUT/edges/bin"
PYTHONPATH=. python3 tests/test_v28.py > "$OUT/edges/full.csv"
(cd "$OUT/edges" && "$DATA/target/release/decisions" --full rootbit > checked.csv)
```
