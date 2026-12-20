# Crust and Sated · community replay

[Dashboard](https://rootbit.org/#community) · [Results](RESULTS.md) · [Paired data](cases.csv.gz) · [Hashes](inputs.sha256)

We built [Crust](https://github.com/Solizardking/Crust/tree/98afa78de1ab010acda1f068feac1ae990b8c611) from pinned sources, using the new 2.6 inputs. The same LiteSVM harness checked all six output words before recording CU for each program including [Sated](../SATED.md).

Crust won all eight operations and all 80,000 shared cases. Its two ELFs cover a subset of the full program. Compare the split Rootbit build to see the effect of narrowing coverage.

| Build | Operations per ELF | ELF bytes |
|---|---|---|
| Rootbit 2.5 | 14 | 10,248 |
| Sated | 14 | 15,672 |
| Rootbit 2.6 | 14 | 10,304 |
| Crust | 1–2 and 9–14 separately | 2,560 and 2,184 |
| Rootbit split | 1–2 and 9–14 separately | 2,112 and 3,104 |

The split Rootbit experiment restricts the dispatcher by opcode range and keeps the formulas in [full.root](../full.root). The fast directory holds the 2.5 control compiled with --no-fast-returns --no-specialize. Its binary matches the previous release. Temporary harness slots `rootbit` and `c` select the same fixed account layout and are mapped explicitly in [report.py](report.py). Each input has equal weight. P95 is nearest rank. The combined chart omits ELF size because the binaries cover different workloads.

## Replay

Run from the repository root with a [prepared financial replay](../README.md), Python 3.12, Git and a fresh output path. The Crust compiler is external code. Use an isolated environment without credentials. The script checks the pinned commit and working tree and verifies hashes before writing results.

```sh
git clone https://github.com/Solizardking/Crust /tmp/rootbit-crust
git -C /tmp/rootbit-crust checkout 98afa78de1ab010acda1f068feac1ae990b8c611
bash compare/community/replay.sh "$DATA" /tmp/rootbit-crust /tmp/rootbit-community
python3 compare/community/prove.py | cmp - compare/community/fast-proof.json
```

The final command needs the verification extra. It checks the optimized full Rootbit binary against the original IR for all 14 operations under the [existing proof assumptions](../../verified/README.md). It makes no equivalence claim for the split builds, Crust or Sated.

## Same-input control

On the full suite 120,000 cases got cheaper and 20,000 were unchanged. The mean dropped from 237.317 to 232.781 CU. The 2.6 binary costs 56 extra bytes. The raw control is pinned in inputs.sha256 under fast/trial.csv.
