# Crust and Sated · community replay

[Dashboard](https://rootbit.org/#community) · [Results](RESULTS.md) · [Paired data](cases.csv.gz) · [Hashes](inputs.sha256)

We reproduced [Solizardking's Crust](https://github.com/Solizardking/Crust/tree/98afa78de1ab010acda1f068feac1ae990b8c611) on the accepted v2.5.0 inputs. The source profiles, native ELFs, filtered inputs and both result CSV files match the upstream [six-operation](https://github.com/Solizardking/Crust/blob/98afa78de1ab010acda1f068feac1ae990b8c611/native/receipts/finance-six-op.json) and [two-operation](https://github.com/Solizardking/Crust/blob/98afa78de1ab010acda1f068feac1ae990b8c611/native/receipts/finance-wide-two-op.json) receipts. The same LiteSVM harness checked the complete output account before recording CU. [Sated](https://github.com/TheTradoor/Sated/blob/6dd8765/docs/sbpf.md) and Rootbit stable reproduced their 14-operation v2.5 results byte for byte.

Crust used less compute on all 80,000 shared inputs, 34.56% less than Rootbit 2.5 by aggregate mean. This is a comparison of concrete builds on the original public corpus. It does not test rejection parity, new seeds, or the six missing operations. The [eleven-way study](../REPORT.md) still requires one dispatcher covering all 14 operations. The partial builds are excluded from that ranking.

| Build | Operations per ELF | ELF bytes |
|---|---|---|
| Rootbit 2.5 | 14 | 10,248 |
| Sated | 14 | 15,672 |
| Rootbit fast | 14 | 10,344 |
| Crust | 1–2 and 9–14 separately | 2,560 and 2,184 |
| Rootbit split | 1–2 and 9–14 separately | 2,152 and 3,104 |

The split Rootbit experiment restricts the dispatcher by opcode range and keeps the formulas in [full.root](../full.root). Both experimental builds enable compact errors and fast returns. Temporary harness slots `rootbit` and `c` select the same fixed account layout and are mapped explicitly in [report.py](report.py). Each input has equal weight. P95 is nearest rank. The combined chart omits ELF size because the binaries cover different workloads.

## Replay

Run from the repository root with a [prepared financial replay](../README.md), Python 3.12, Git and a fresh output path. The Crust compiler is external code. Use an isolated environment without credentials. The script checks the pinned commit and working tree and verifies hashes before writing results.

```sh
git clone https://github.com/Solizardking/Crust /tmp/rootbit-crust
git -C /tmp/rootbit-crust checkout 98afa78de1ab010acda1f068feac1ae990b8c611
bash compare/community/replay.sh "$DATA" /tmp/rootbit-crust /tmp/rootbit-community
python3 compare/community/prove.py | cmp - compare/community/fast-proof.json
```

The final command needs the verification extra. It checks the optimized full Rootbit binary against the original IR for all 14 operations under the [existing proof assumptions](../../verified/README.md). It makes no equivalence claim for the split builds, Crust or Sated.

## Compiler preview

`--fast-returns` inlines success exits in eligible optimized fixed-layout programs with wide helpers. It saved one CU on 130,000 full-suite inputs, left 10,000 unchanged and added 96 bytes. Keep the default for the stable benchmark. Use `--budget-bytes` to prevent an oversized build from replacing an artifact.

```sh
python3 rootbit.py --compact-errors --fast-returns --budget-bytes 10344 compare/full.root -o /tmp/fast.so
```
