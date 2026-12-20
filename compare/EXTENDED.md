# Rootbit 2.5 release and development samples

The release uses 290000 + 100 × opcode + batch. The earlier 280000 series was used during optimization. Every operation has 10,000 unique accepted inputs in the release. The development and short-power holdout panels are archived v2.3 experiments.

## Reproduction

Start from a prepared [finance replay](README.md) directory, the pinned
lean-rattle checkout and [integrated binaries](../integrated/README.md).
Use separate scratch directories for finance and signed cases.
Run from the repository root with the offline Cargo dependencies installed.

```sh
mkdir -p "$DATA/release"
cp "$DATA/full.csv" "$DATA/release/"
ln -sfn ../bin "$DATA/release/bin"
for port in rootbit assembly c rust pinocchio quasar anchor typesol lean rattle sated; do
    (cd "$DATA" && target/release/decisions --full "$port" > "release/$port.csv")
done
python3 compare/extended.py finance "$DATA/release" > finance.json
bash integrated/extended.sh "$SIGNED"
python3 compare/extended.py signed "$SIGNED" > signed.json
python3 compare/extended_report.py finance.json signed.json compare/extended-{short,holdout}.json > compare/EXTENDED_RESULTS.md
```

Finance uses ten batches of 1,000 unique accepted inputs per operation.
The development seed is 230000 + 100 times the opcode + the zero-based batch index.
The generator alternates upstream and full-width draws and skips invalid
results. LiteSVM checks all six output words. The assembly port expands
expressions mechanically. Each comparison uses the same opcode and case ID.

Signed DeFi uses seed 250005, synthetic accounts, PDA validation, two SPL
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
16-round bound. The default ELF adds one instruction (8 bytes).

The 12 baseline losses to Lean-SVM on the extended finance sample suggested
this change. These inputs therefore serve as development cases for the
development build. They are not an independent evaluation of that optimization.
The linked checker matches each edge against the successor's register
template, including constants and derived expressions. See the [arithmetic checks](../verified/README.md#linked-arithmetic-in-23) for the proof boundary.

The separate Fee schedule holdout uses seeds 240800 through 240809. The
validator requires no overlap with the development inputs for opcode 8.
It only evaluates this one operation on new data. Results are maintained
by the project and have not been independently audited.

See the [release results](extended-finance.json), [development ablation](extended-short.json), [holdout](extended-holdout.json) and [signed sample](extended-signed.json). The twelve development exceptions are listed in [control.json](control.json). Regenerate the report from these files.

```sh
python3 compare/extended_report.py compare/extended-{finance,signed,short,holdout}.json | cmp - compare/EXTENDED_RESULTS.md
```

The [proof summary](finance-proof.json) binds all 14 operations to the 10,248-byte release ELF.
