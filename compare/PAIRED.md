# Rootbit 2.8 · Receipt Claim

[Dashboard](https://rootbit.org/#claim) · [Results](PAIRED_RESULTS.md) · [Full ranking](paired-finance.json) · [Paired CU](paired.csv.gz) · [Checksums](paired.sha256)

## What changed

We inspected [Crust's wide finance emitter](https://github.com/Solizardking/Crust/blob/98afa78de1ab010acda1f068feac1ae990b8c611/compiler/sbpf_finance_wide.py) and [notes](https://github.com/Solizardking/Crust/blob/98afa78de1ab010acda1f068feac1ae990b8c611/native/FINANCE-WIDE.md). Crust recognizes a finance source profile and emits a two-operation program for Wallet and Claim. It branches on the size of the divisor and shares normalization across the two results. The six other common operations run in a separate program.

Rootbit 2.7 calls a general wide division routine twice. The new [compiler pass](../rb/paired.py) recognizes a narrow terminal instruction sequence for two floor ratios sharing a numerator factor and a denominator. It requires unsigned guards, specific post-allocation registers, no incoming edges into the body and a success exit. It does not depend on the operation number or the names of the program, fields or variables. Other shapes keep the general lowering.

For paid a, raised d, used y and purchased x, the results are floor(a x / d) and floor(a (d − y) / d). We require 0 < d, a ≤ d and y ≤ d.

- Below 2^42, split a into two base-2^21 digits. Divide x into quotient and remainder first. Carry the remainder of the high digit into the low digit before rounding. A zero refund skips the second division.
- Otherwise normalize a and d together. A single forward local routine computes the high product with 32-bit limbs and uses two corrected quotient digits. The second invocation reuses the normalized denominator. The branch for an already normalized denominator reuses the top bits from the size test.

This is opt-in. The 14-operation ELF grew from 10,264 to 11,264 bytes. Handwritten sBPF takes 11,288 bytes. The other 13 operations retained their measured costs case by case.

## Measurement

All 11 full implementations, the 2.7 control and both pinned Crust programs ran in LiteSVM. The harness validated the six output words on every accepted input. We reused binary artifacts for competitors and reran their measurements. The release uses seed 350000 + 100 × opcode + batch, distinct from development (330000 series). Each operation mixes 5,000 upstream candidates with 5,000 wider draws. Crust has no entries on the other six operations. The separate micro and signed DeFi studies retain the 2.6 baseline.

| Receipt Claim | Rootbit 2.8 CU | Crust CU |
|---|---:|---:|
| Upstream distribution, mean | 77.654 | 80.000 |
| Wider draws, mean | 170.904 | 189.176 |
| Combined mean | 124.279 | 134.588 |
| P95 | 184 | 204 |
| Maximum | 198 | 236 |

These are synthetic inputs, with no token transfers or signature verification. Comparisons are project-maintained and depend on the input distribution.

## Reproduction

Prepare the [baseline replay](README.md) and [Crust build](community/README.md). Set DATA to the baseline directory, RATTLE to the pinned lean-rattle checkout, and COMMUNITY to the prepared community output. Use a fresh scratch directory.

```bash
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay28.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/paired.sha256")
git diff --exit-code -- compare/paired* compare/PAIRED_RESULTS.md docs/paired.js
python3 compare/proof28.py | cmp - compare/paired-proof.json
python3 -m unittest discover -s tests -p test_v28.py
```

For additional differential cases in LiteSVM, run the following from the checkout root after the replay.

```bash
mkdir "$OUT/edges"
ln -s "$OUT/bin" "$OUT/edges/bin"
PYTHONPATH=. python3 tests/test_v28.py > "$OUT/edges/full.csv"
(cd "$OUT/edges" && "$DATA/target/release/decisions" --full rootbit > checked.csv)
```

The [proof report](paired-proof.json) validates IR to ELF equivalence for the other 13 arms under the [existing assumptions](../verified/README.md). For Claim it checks arithmetic identities and bounds. The new instruction sequence has differential coverage including 9,660 additional cases around word boundaries and a carry regression. Full IR to ELF equivalence for this new arm remains open. Use the [2.7 control](LIVE.md) for the earlier 14-arm certificate.
