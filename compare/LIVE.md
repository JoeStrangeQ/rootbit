# Rootbit 2.7 · live register allocation

[Shared eight](https://rootbit.org/#shared) · [Full fourteen](https://rootbit.org/#full) · [Raw Rootbit results](live.csv.gz) · [Paired summary](live-finance.json) · [IR to ELF checks](live-proof.json)

We reran Rootbit on the pinned 2.6 finance inputs, 10,000 successes per operation. The other implementations reuse [full results](results.csv.gz) and [Crust observations](community/cases.csv.gz) on those same inputs. These cases were available during optimization. This is a matched comparison maintained by the project, not a new holdout or external audit.

| Workload | Rootbit 2.6 | Rootbit 2.7 | Crust |
|---|---:|---:|---:|
| Mean CU, shared 8 | 96.391 | 95.016 | 67.715 |
| Vault coverage | 51 | 50 | 50 |
| Receipt claim | 233.034 | 229.034 | 134.675 |
| Mean CU, full 14 | 232.781 | 231.567 | — |
| Full ELF bytes | 10,304 | 10,264 | — |

Crust runs two binaries with 2 and 6 operations. The other eleven implementations use one 14-operation binary each. Crust won 70,000 shared cases and tied 10,000 against Rootbit. We exclude size from the shared comparison. In the full suite Rootbit led 140,000 cases and all 14 operations by mean, P95 and maximum. The signed DeFi and other historical studies retain their 2.6 binaries.

## Replay

Use a [prepared replay](README.md) with full.csv and set DATA to its absolute path. Run from the checkout root. Use a new scratch directory so the baseline stays intact.

```bash
set -eo pipefail
scratch=$(mktemp -d)
mkdir -p "$scratch/bin/rootbit"
cp "$DATA/full.csv" "$scratch/"
python3 rootbit.py --compact-errors --live-alloc compare/full.root -o "$scratch/bin/rootbit/full.so"
(cd "$scratch" && "$DATA/target/release/decisions" --full rootbit >rootbit.csv)
(cd "$scratch" && "$DATA/target/release/decisions" --full rootbit --reject >/dev/null)
gzip -dc compare/live.csv.gz | cmp - "$scratch/rootbit.csv"
python3 compare/live.py | cmp - compare/live-proof.json
python3 compare/community/shared.py
git diff --exit-code docs/shared.js
```

The live allocation switch is opt-in for eligible optimized compact programs. It uses a backwards liveness pass over forward branches, tracks constants at joins and removes selected stack spills. It is a limited allocator for fixed layouts. The proof checks the emitted finance program under the [existing ABI and helper assumptions](../verified/README.md).
