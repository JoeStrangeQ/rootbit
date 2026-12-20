# Adaptive lowering in Rootbit 2.9

[Crust results](ADAPTIVE_RESULTS.md) · [Full results](adaptive-finance.json) · [Raw paired CU](adaptive.csv.gz) · [Dashboard](https://rootbit.org/#full)

Use `--compact-errors --adaptive` for fixed-layout programs. This includes live allocation and paired ratios. The default build keeps detailed errors. A bounded switch is rebuilt as a comparison tree weighted by interval width and arm length. Backward analysis keeps initial zeros where some path can leave a field unwritten. Local rewrites simplify clamps, saturation, explicit wrapping and repeated arithmetic. The tree uses static costs and never sees replay inputs.

Compared with the same-input 2.8 control (`--compact-errors --pair-ratios`), the ELF shrinks from 11,264 to 10,944 bytes and mean CU falls from 224.016 to 217.551. Wallet falls from 64.729 to 61.399, Vesting from 64.752 to 53.213, Compute Budget from 92.286 to 77.147 and Leader Priority from 118.500 to 106.000.

## Scope

Each selector mixes 5,000 upstream cases and 5,000 wider draws using seed 390000 + 100 × selector + batch. LiteSVM checks six output words. The 11 full ports ran 140,000 accepted inputs each. Rootbit led by mean, P95 and maximum on all 14 operations and had strictly lower CU on every paired input. Crust ran only the eight shared operations in two binaries. Rootbit won Claim, tied Vault and lost six by mean. Competitor binaries were reused and remeasured. These synthetic decisions exclude CPIs. See [port differences](README.md) before extrapolating to deployed programs.

## Verification

[Receipt Claim certificate](adaptive-proof.json) covers selector 2 under the existing [single-account model](../verified/README.md). The checker decodes 150 linked slots, checks symbolic register expressions, branches, output offsets, 22 normalization classes and two digit correction sequences. It composes them with the product, rounding and division rules and compares successful outputs and acceptance with IR. It assumes the local-call ABI, valid account serialization and modeled sBPF semantics. This is a scoped translation check. Other adaptive arms have replay coverage here. Prior proofs apply to their own ELF hashes.

## Reproduction

Prepare the [baseline replay](README.md) and [Crust build](community/README.md). Set DATA to the baseline directory, RATTLE to the pinned lean-rattle checkout, and COMMUNITY to the prepared community output. Use a fresh scratch directory.

```bash
set -eo pipefail
OUT=$(mktemp -d)
bash compare/replay29.sh "$DATA" "$OUT" "$RATTLE" "$COMMUNITY"
(cd "$OUT" && sha256sum -c "$OLDPWD/compare/adaptive.sha256")
git diff --exit-code -- compare/adaptive* compare/ADAPTIVE_RESULTS.md docs/adaptive.js
python3 compare/proof29.py | cmp - compare/adaptive-proof.json
python3 -m unittest discover -s tests -p test_v29.py
```

For additional differential cases in LiteSVM, run the following from the checkout root after the replay.

```bash
mkdir "$OUT/edges"
ln -s "$OUT/bin" "$OUT/edges/bin"
PYTHONPATH=. python3 tests/test_v28.py > "$OUT/edges/full.csv"
(cd "$OUT/edges" && "$DATA/target/release/decisions" --full rootbit > checked.csv)
```
