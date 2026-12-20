# Rootbit 3.1 · full Crust replay

[Operation results](TUNED_RESULTS.md) · [All implementations](tuned-finance.json) · [Raw paired CU](tuned.csv.gz) · [Dashboard](https://rootbit.org/#crust)

[Solizardking contributed a full replay](https://github.com/SrMessiSOL/rootbit/pull/5). We independently compiled the [reviewed revision](https://github.com/Solizardking/Crust/tree/af4cd41c8e0a80fd7117f6406f98e1b9d31c183f) and matched the 10,184-byte ELF digest from the submission. The submission compared against an older Rootbit build. Here both new programs run on fresh inputs. No Crust code or binaries are bundled.

| Program | Mean CU | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|
| Rootbit 3.1 | 199.328 | 472 | 2,598 | 9,688 |
| Crust full | 154.472 | 400 | 803 | 10,184 |

The 3.0 control averages 208.027 CU on these same inputs. Against the full Crust binary, Rootbit wins 39,324 cases, ties 29,151 and loses 71,525. Rootbit leads Receipt Claim, Vesting, Rent Transition and Block Admission among the original eight operations and also Pump Purchase among the six additions. Vault ties. The legacy split comparison uses two different Crust binaries on selectors 1, 2 and 9–14. Rootbit leads only Claim there. The CSV identifies those readings separately as `crust_split`.

The previous ten full competitors still trail Rootbit on all 140,000 cases. The JSON includes their comparison separately as `prior_field`. All twelve implementations process the same 80-byte instruction and six output words for each accepted case. Each selector mixes 5,000 upstream inputs and 5,000 wider draws using seed 470000 + 100 × selector + batch. Development used 3.0 vectors. We reran pinned competitor artifacts in the existing LiteSVM harness. These arithmetic benchmarks exclude signatures, CPIs and token transfers. See [limitations](README.md).

## Compiler and checks

Use `--compact-errors --tuned` for the optional profile. This includes global allocation. The compiler sinks loads into branches that consume them, moves bounds checks to relevant leaves, eliminates redundant overflow guards using unsigned ranges and promotes frame slots into free registers. Scaled powers skip multiplication by the fixed-point identity.

The [verification report](tuned-proof.json) covers linked IR equivalence for Claim, Vesting, Vault Coverage, Rent Transition and Block Admission under the [existing ABI model](../verified/README.md). It checks the modified power loop and individual budget rounding, saturation, priority cost and wrapping properties. These local arithmetic lemmas do not prove the entire budget or priority arms. Other selectors have differential replay coverage.

## Reproduction

Prepare the [baseline replay](README.md) and [legacy Crust artifacts](community/README.md). Set DATA, RATTLE and COMMUNITY as in [3.0](GLOBAL.md). CRUST points to a separately authorized checkout at the linked revision. The script checks the compiled hash. Install the verification extra with Z3 4.13.4.

```sh
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay31.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY" "$CRUST"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/tuned.sha256")
git diff --exit-code -- compare/tuned* compare/TUNED_RESULTS.md docs/tuned.js
python3 compare/proof31.py | cmp - compare/tuned-proof.json
python3 -m unittest discover -s tests -p test_v31.py
```
