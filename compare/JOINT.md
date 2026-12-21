# Offline replay for Rootbit and Crust

This is a local rehearsal for [Crust’s proposal](https://github.com/SrMessiSOL/rootbit/pull/5).
The [receipt](joint-x.json) uses the public X post ID as a decimal u64 seed.
Preserve it exactly when reading JSON. It exceeds the JavaScript safe integer range.
The inputs were public and neither party has signed this receipt.

From the repository root, set RATTLE to the Rattle checkout containing vectors/,
RUNNER to the release decisions executable and CRUST to the finance ELF matching
the Crust entry in fused34.sha256. Choose a fresh output directory.

```sh
python3 rootbit.py --compact-errors --fused compare/full.root -o /tmp/rootbit-full.so
python3 compare/joint.py --rattle "$RATTLE" --runner "$RUNNER" \
  --rootbit /tmp/rootbit-full.so --crust "$CRUST" \
  --seed 2134776683299483839 --out replay-x
```

Both runs use the same harness slot named rootbit. The directory and ELF digest
identify the implementation. Compare plan.json before comparing results.
The decisions runner checks six output words per input against the oracle.
A failed assertion stops the run before receipt.json is written. Pair rows by
operation and case. Wins count strictly lower Rootbit CU. P95 uses nearest rank.

For the joint run, agree on a host and publish hashes of both binaries, runner,
generator, oracle, protocol and tool versions before drawing a fresh seed together.
Run offline and retain both raw CSVs, inputs, plan and receipt for independent review.
These 14 × 10,000 examples test agreement on sampled inputs. A formal claim
requires a separate specification, assumptions and proof tied to the exact ELF.
