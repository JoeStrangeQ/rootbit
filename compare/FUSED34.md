# Rootbit 3.4 · full Crust replay

[Operation results](FUSED34_RESULTS.md) · [All implementations](fused34-finance.json) · [Raw paired CU](fused34.csv.gz) · [Dashboard](https://rootbit.org/benchmarks.html#crust)

[Solizardking contributed a full replay](https://github.com/SrMessiSOL/rootbit/pull/5). We independently compiled the [reviewed revision](https://github.com/Solizardking/Crust/tree/af4cd41c8e0a80fd7117f6406f98e1b9d31c183f) and matched the 10,184-byte ELF digest from the submission. The submission compared against an older Rootbit build. Here both new programs run on fresh inputs. No Crust code or binaries are bundled.

| Program | Mean CU | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|
| Rootbit 3.4 | 147.563 | 391 | 806 | 8,840 |
| Crust full | 154.334 | 400 | 870 | 10,184 |

The 3.3 control averages 161.498 CU on these same inputs. Against the full Crust binary, Rootbit wins 84,991 cases, ties 26,886 and loses 28,123. Rootbit leads eleven operations by mean CU. Vault ties. Crust leads Add Liquidity and Output-fee Swap. The CSV also records a separate historical comparison with two split Crust binaries on selectors 1, 2 and 9–14. Rootbit leads Claim and Leader Priority in that comparison.

The previous ten full competitors still trail Rootbit on all 140,000 cases. The JSON includes their comparison separately as `prior_field`. All twelve implementations process the same 80-byte instruction and six output words for each accepted case. Each selector mixes 5,000 upstream inputs and 5,000 wider draws using seed 590000 + 100 × selector + batch. Development used 3.3 vectors. We reran pinned competitor artifacts in the existing LiteSVM harness. These arithmetic benchmarks exclude signatures, CPIs and token transfers. See [limitations](README.md).

## Compiler and checks

Use `--compact-errors --fused` for this fixed-layout comparison. The low product wraps once and the upper word uses a carry from the cross terms. For divisors d of at least 2³² the normalizer scales both operands by floor((2⁶⁴−1)/d). This leaves a one-limb multiplier and a normalized divisor. Digit correction reuses the radix register after the split. The entry pointer stays live.

The allocator follows copies across branch joins and moves the first minimum check ahead of the second same-denominator floor in a terminal pair. This frees a register and removes a spill. Both quotient calculations still run independently. The dispatcher checks the lowest valid selector before rejecting zero. Claim costs one more CU on the same inputs.

The [Z3 report](fused34-proof.json) checks write locations and independence from previous output data across all 14 selectors under the [owned-account model](../verified/README.md). Linked IR equivalence covers Wallet, Claim, Add, Remove, Vesting, Vault, Rent, Compute Budget, Leader Priority and Block. The swaps, Pump and Fee Schedule remain open for whole-operation equivalence. Helper lemmas and replay are separate evidence.

## Signed settlement

Run `bash integrated/replay34.sh "$OUT/signed"` with the [settlement prerequisites](../integrated/STRESS.md). Seed 600034 generates 10,000 signed LiteSVM cases each for swap, stake, repay and fill across nine implementations with PDA checks and two SPL Token transfers. The [report](signed34.json) excludes the extra Rootbit-only liquidation from the aggregate. These independent programs use the default compiler, outside the fixed-layout fused optimization. Crust and Sated have no signed settlement submissions in this replay. See [submission requirements](../integrated/SETTLEMENT33.md).

## Reproduction

Prepare the [baseline replay](README.md) and [legacy Crust artifacts](community/README.md). Set DATA, RATTLE and COMMUNITY as in [3.0](GLOBAL.md). CRUST points to the compiled full ELF from the linked revision. The script checks the compiled hash. Install the verification extra with Z3 4.13.4.

```sh
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay34.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY" "$CRUST"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/compact34.sha256")
git diff --exit-code -- compare/fused34* compare/FUSED34_RESULTS.md docs/fused34.js
python3 compare/proof34.py | cmp - compare/fused34-proof.json
python3 -m unittest discover -s tests -p test_v34.py
```
