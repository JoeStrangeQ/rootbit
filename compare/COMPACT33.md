# Rootbit 3.3 · full Crust replay

[Operation results](COMPACT33_RESULTS.md) · [All implementations](compact33-finance.json) · [Raw paired CU](compact33.csv.gz) · [Dashboard](https://rootbit.org/#crust)

[Solizardking contributed a full replay](https://github.com/SrMessiSOL/rootbit/pull/5). We independently compiled the [reviewed revision](https://github.com/Solizardking/Crust/tree/af4cd41c8e0a80fd7117f6406f98e1b9d31c183f) and matched the 10,184-byte ELF digest from the submission. The submission compared against an older Rootbit build. Here both new programs run on fresh inputs. No Crust code or binaries are bundled.

| Program | Mean CU | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|
| Rootbit 3.3 | 161.533 | 438 | 731 | 9,272 |
| Crust full | 154.383 | 400 | 799 | 10,184 |

The 3.2 control averages 163.062 CU on these same inputs. Against the full Crust binary, Rootbit wins 47,536 cases, ties 22,453 and loses 70,011. Rootbit leads Receipt Claim, Vesting, Rent Transition and Block Admission among the original eight operations and also Pump Purchase and Fee Schedule among the six additions. Vault ties. The legacy split comparison uses two different Crust binaries on selectors 1, 2 and 9–14. Rootbit leads only Claim there. The CSV identifies those readings separately as `crust_split`.

The previous ten full competitors still trail Rootbit on all 140,000 cases. The JSON includes their comparison separately as `prior_field`. All twelve implementations process the same 80-byte instruction and six output words for each accepted case. Each selector mixes 5,000 upstream inputs and 5,000 wider draws using seed 550000 + 100 × selector + batch. Development used 3.2 vectors. We reran pinned competitor artifacts in the existing LiteSVM harness. These arithmetic benchmarks exclude signatures, CPIs and token transfers. See [limitations](README.md).

## Compiler and checks

Use `--compact-errors --compact-wide` for the fixed ABI benchmark. A divisor with bit 63 set skips the normalization ladder in the 128-bit division routine. The routine saves the input pointer in its own frame only on the digit path. Add and Remove Liquidity reuse that pointer across consecutive divisions. The allocator coalesces dying registers, forwards comparison operands and removes duplicate wide constants. Dispatch weights favor short arms. Pump Purchase regresses by 5.10 CU. See the per-operation table.

The [Z3 report](compact33-proof.json) checks write locations and independence from previous output data across all 14 selectors under the [owned-account model](../verified/README.md). Linked IR equivalence covers Wallet, Claim, Add, Remove, Vesting, Vault, Rent, Compute Budget and Block. The swaps, Pump, Fee Schedule and Leader Priority remain open for whole-operation equivalence. Helper lemmas and replay are separate evidence.

## Signed settlement

Run `bash integrated/replay33.sh "$OUT/signed"` with the [settlement prerequisites](../integrated/STRESS.md). Seed 560033 generates 10,000 signed LiteSVM cases each for swap, stake, repay and fill across nine implementations with PDA checks and two SPL Token transfers. The [report](signed33.json) excludes the extra Rootbit-only liquidation from the aggregate. These independent programs use the default compiler, outside the fixed-layout compact wide optimization. Crust and Sated have no signed settlement submissions in this replay. See [submission requirements](../integrated/SETTLEMENT33.md).

## Reproduction

Prepare the [baseline replay](README.md) and [legacy Crust artifacts](community/README.md). Set DATA, RATTLE and COMMUNITY as in [3.0](GLOBAL.md). CRUST points to the compiled full ELF from the linked revision. The script checks the compiled hash. Install the verification extra with Z3 4.13.4.

```sh
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay33.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY" "$CRUST"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/compact33.sha256")
git diff --exit-code -- compare/compact33* compare/COMPACT33_RESULTS.md docs/compact33.js
python3 compare/proof33.py | cmp - compare/compact33-proof.json
python3 -m unittest discover -s tests -p test_v33.py
```
