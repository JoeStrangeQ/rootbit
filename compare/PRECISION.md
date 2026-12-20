# Rootbit 3.2 · full Crust replay

[Operation results](PRECISION_RESULTS.md) · [All implementations](precision-finance.json) · [Raw paired CU](precision.csv.gz) · [Dashboard](https://rootbit.org/#crust)

[Solizardking contributed a full replay](https://github.com/SrMessiSOL/rootbit/pull/5). We independently compiled the [reviewed revision](https://github.com/Solizardking/Crust/tree/af4cd41c8e0a80fd7117f6406f98e1b9d31c183f) and matched the 10,184-byte ELF digest from the submission. The submission compared against an older Rootbit build. Here both new programs run on fresh inputs. No Crust code or binaries are bundled.

| Program | Mean CU | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|
| Rootbit 3.2 | 163.102 | 450 | 724 | 9,496 |
| Crust full | 154.415 | 400 | 780 | 10,184 |

The 3.1 control averages 199.058 CU on these same inputs. Against the full Crust binary, Rootbit wins 44,105 cases, ties 24,001 and loses 71,894. Rootbit leads Receipt Claim, Vesting, Rent Transition and Block Admission among the original eight operations and also Pump Purchase and Fee Schedule among the six additions. Vault ties. The legacy split comparison uses two different Crust binaries on selectors 1, 2 and 9–14. Rootbit leads only Claim there. The CSV identifies those readings separately as `crust_split`.

The previous ten full competitors still trail Rootbit on all 140,000 cases. The JSON includes their comparison separately as `prior_field`. All twelve implementations process the same 80-byte instruction and six output words for each accepted case. Each selector mixes 5,000 upstream inputs and 5,000 wider draws using seed 510000 + 100 × selector + batch. Development used 3.1 vectors. We reran pinned competitor artifacts in the existing LiteSVM harness. These arithmetic benchmarks exclude signatures, CPIs and token transfers. See [limitations](README.md).

## Compiler and checks

Use `--compact-errors --precision`. For a bounded factor y ≤ d, split x into qd + r and compute qy plus the rounded ry/d. The compiler checks the worst-case product and rounding bias before specializing. It tracks bounds on immutable instruction loads, which helps both AMM fee conventions. Other products keep the wide fallback. Fee Schedule splits factors into base 10⁹ limbs and rounds once per product at scale 10¹⁸. Add and Remove Liquidity forward call results directly across independent stack restores. The size budget disables load duplication. Wallet, Claim, Pump and Block cost more than the control. See the per-operation table.

The [Z3 report](precision-proof.json) checks write locations and independence from previous output data across all 14 selectors under the [owned-account model](../verified/README.md). Linked IR equivalence covers Wallet, Claim, Add, Remove, Vesting, Vault, Rent and Block. The swaps, Pump, Fee Schedule, Compute Budget and Leader Priority remain open for whole-operation equivalence. Helper lemmas and replay are separate evidence.

## Signed settlement

Run `bash integrated/replay32.sh "$OUT/signed"` with the [settlement prerequisites](../integrated/STRESS.md). Seed 520032 generates 10,000 signed LiteSVM cases each for swap, stake, repay and fill across nine implementations with PDA checks and two SPL Token transfers. The [report](signed32.json) excludes the extra Rootbit-only liquidation from the aggregate. These independent programs use the default compiler, outside the fixed-layout precision optimization. No mainnet transactions are involved.

## Reproduction

Prepare the [baseline replay](README.md) and [legacy Crust artifacts](community/README.md). Set DATA, RATTLE and COMMUNITY as in [3.0](GLOBAL.md). CRUST points to the compiled full ELF from the linked revision. The script checks the compiled hash. Install the verification extra with Z3 4.13.4.

```sh
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay32.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY" "$CRUST"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/precision.sha256")
git diff --exit-code -- compare/precision* compare/PRECISION_RESULTS.md docs/precision.js
python3 compare/proof32.py | cmp - compare/precision-proof.json
python3 -m unittest discover -s tests -p test_v32.py
```
