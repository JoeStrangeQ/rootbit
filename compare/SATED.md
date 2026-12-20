# Community replay · Sated vs Rootbit 2.3 and 2.4

**Update for 2.5** · Sated is now part of the [eleven-way replay](EXTENDED_RESULTS.md). Vault Coverage costs 53 CU in Rootbit 2.5 and 54 in Sated. The historical steps below use the v2.4.0 checkout.

[TheTradoor's submission](https://github.com/TheTradoor/Sated/blob/6dd8765/docs/sbpf.md) wins Vault Coverage by 14 CU (20.59% less compute). Both programs dispatch all 14 operations from one ELF each. In each corpus Sated won every Vault Coverage case and Rootbit won every case in the remaining 13 operations.

| Release | Program | Mean CU | P95 | Max | Vault Coverage | Paired wins |
|---|---|---:|---:|---:|---:|---:|
| 2.4 | Rootbit | 238.050 | 488 | 2,703 | 68 | 130,000 |
| 2.4 | Sated | 750.513 | 2,293 | 14,160 | 54 | 10,000 |
| 2.3 | Rootbit | 238.478 | 488 | 2,334 | 68 | 130,000 |
| 2.3 | Sated | 753.043 | 2,293 | 12,091 | 54 | 10,000 |
| Development | Rootbit | 238.360 | 487 | 2,574 | 68 | 130,000 |
| Development | Sated | 753.133 | 2,293 | 13,462 | 54 | 10,000 |

The original ten implementations remain in the [main study](REPORT.md). Adding Sated changes the outright leader count for Rootbit to **13/14 operations and 130,000/140,000 inputs**. This separate local replay covers accepted inputs and output equality in LiteSVM. It makes no claim about full equivalence or invalid inputs. The GitHub Actions replay covers the original study.

## Replay

Use Python 3.12, the [pinned oracle and Rust toolchain](README.md), and Anza platform-tools v1.57. Set SATED, ORACLE and SATED_PLATFORM_TOOLS to absolute paths. Check out Sated at 6dd8765 and export SATED_PLATFORM_TOOLS. From the Rootbit repository run

```sh
set -eu
work=$(mktemp -d)
mkdir -p "$work/bin/c" "$work/bin/rootbit"
(cd "$SATED" && python3.12 -m sated build examples/solana/finance.sated dispatch --target sbpf -o "$work/bin/c/full.so")
python3.12 rootbit.py --compact-errors compare/full.root -o "$work/bin/rootbit/full.so"
sha256sum "$work/bin/c/full.so"
export CARGO_TARGET_DIR="$work/target"
cargo +stable build --release --locked --manifest-path suite/harness/Cargo.toml --bin decisions
python3.12 compare/full.py "$ORACLE" > "$work/full.csv"
(cd "$work" && for impl in c rootbit; do
  "$CARGO_TARGET_DIR/release/decisions" --full "$impl" > "$impl.csv"
done)
echo "$work"
```

The local harness slot named `c` contains Sated only for this comparison. The 15,672-byte Sated ELF has SHA-256 `1c705b517130a3d4b3bfa522814f0aaa5b778dfd1adf72c71c1a6f70f6ebaaed`. Rootbit's compact financial ELF is 10,216 bytes and identical across releases. For development append `--development` to the generator command. For v2.3 use the generator from d628b6d. Join results by operation and case, compare CU strictly and take the nearest-rank P95 across all 140,000 inputs per program. Operation 10 is Vault Coverage.
