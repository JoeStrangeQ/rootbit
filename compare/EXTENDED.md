# Extended replay for v2.3 development

This experiment keeps the v2.2 measurements separate. The finance compiler and
the ten measured ELFs are unchanged. The study tests generalization to other
inputs drawn from the same distributions. It cannot establish performance on
arbitrary programs.

## Reproduction

Start from a prepared [finance replay](README.md) directory, the pinned
lean-rattle checkout and [integrated binaries](../integrated/README.md).
Use separate scratch directories for finance and signed cases.
Run from the repository root with the offline Cargo dependencies installed.

```sh
bash compare/extended.sh "$DATA" "$RATTLE"
python3 compare/extended.py finance "$DATA/extended" > finance.json
bash integrated/extended.sh "$SIGNED"
python3 compare/extended.py signed "$SIGNED" > signed.json
bash compare/short_power.sh "$DATA"
python3 compare/extended.py short "$DATA/extended" > short.json
ROOTBIT_SHORT_POWER=1 bash compare/prove_finance.sh "$DATA/extended/short/bin/rootbit/full.so" > short-proof.json
bash compare/holdout.sh "$DATA" "$RATTLE"
python3 compare/extended.py holdout "$DATA/extended/holdout" > holdout.json
python3 compare/extended_report.py finance.json signed.json short.json holdout.json > compare/EXTENDED_RESULTS.md
```

Finance uses ten batches of 1,000 unique accepted inputs per operation.
The seed is 230000 + 100 times the opcode + the zero-based batch index.
The generator alternates upstream and full-width draws and skips invalid
results. LiteSVM checks all six output words. The assembly port expands
expressions mechanically. Each comparison uses the same opcode and case ID.

Signed DeFi uses seed 230005, synthetic accounts, PDA validation, two SPL
Token CPIs and six rollback checks per success. The fee payer receives 10
simulated SOL to cover all signed success and failure paths. No network
transactions are sent. Rattle lacks this multi-account settlement path.
Liquidation runs only on Rootbit and includes two more rollback checks per
success. Only successful executions contribute CU to the tables.

Each aggregate weights the paired operations equally. P95 uses nearest rank.
A win requires strictly lower CU than every other implementation for the
same input. Ties for first are counted separately. The validator checks
case IDs, program lengths and positive CU, plus payout and common bumps
for signed transactions. Input hashes identify the exact CSV files.

## Short power experiment

With `--short-power` the compiler returns zero as soon as a square rounds
to zero with positive exponent remaining. The domain checks and the
zero-exponent case precede this exit. A 16-bit suffix must still contain
a set bit, so multiplying the accumulator by zero is inevitable. The new
edge has a separate bit-vector check. The loop still has the original
16-round bound. The opt-in ELF adds one instruction (8 bytes).

The 12 baseline losses to Lean-SVM on the extended finance sample suggested
this change. These inputs therefore serve as development cases for the
optional build. They are not an independent evaluation of that optimization.
The linked checker matches each edge against the successor's register
template, including constants and derived expressions. The mapping between
the register model and integer lemmas still needs human review.

The separate Fee schedule holdout uses seeds 240800 through 240809. The
validator requires no overlap with the development inputs for opcode 8.
It only evaluates this one operation on new data. Results are maintained
by the project and have not been independently audited.

The baseline [finance summary](extended-finance.json) includes each of the
12 losing case IDs. See also the [short power](extended-short.json),
[holdout](extended-holdout.json) and [signed](extended-signed.json)
summaries. Regenerate the report from these files without rerunning the VM
with the following command.

```sh
python3 compare/extended_report.py compare/extended-{finance,signed,short,holdout}.json | cmp - compare/EXTENDED_RESULTS.md
```

The [conditional proof summary](short-proof.json) binds all 14 operations to the 10,216-byte trial ELF.
