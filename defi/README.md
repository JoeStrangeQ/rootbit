# Signed DeFi reference programs

[Measurements](REPORT.md) · [Inputs and expected outputs](vectors.csv) · [Transaction harness](harness/src/main.rs) · [Differential oracle](harness/examples/differential.rs)

These are executable, fixed-capacity programs on LiteSVM 0.18.1. Each keeps persistent state in one writable program-owned account whose key signs the transaction. The market operator and user co-sign a transaction containing the program instruction and one or two top-level classic SPL Token transfers. The harness initializes token accounts to match reserves or collateral, submits transactions, checks the complete program data and four token balances, and verifies that a failed last transfer rolls back all changes.

**Trust assumption.** The operator must approve the correct transfers. The ledger alone does not enforce settlement, calculate fresh oracle prices or custody funds through PDAs. This design measures state transition costs across toolchains with the same client-side settlement. It is unsuitable for permissionless custody. For separate program-enforced PDA and signed CPI examples see [vault and escrow](../bench/REPORT.md).

## Operations

* **AMM** keeps two reserves and two accumulated fee counters. It swaps in both directions with a 30 basis point fee, minimum output and a nondecreasing constant product. Output rounds down using the fee-adjusted input. The fee counters floor to whole units and do not drive pricing.
* **Staking** stores stake, unclaimed rewards, last epoch and remaining reward pool. Stake and unstake settle elapsed rewards before changing principal. Claim is capped by accrued rewards and pool balance. An operator supplies monotonic epochs. Rewards floor at one unit per thousand staked per epoch. Fractional carry is omitted.
* **Lending** stores pledged collateral, free collateral, outstanding principal and available lending capital. Deposit, borrow, repay and withdrawal enforce a 50% loan-to-value ceiling with fixed 1:1 valuation, one borrower and no interest, oracle or liquidation.
* **Order book** stores two ordered ask price and quantity pairs. It accepts a best ask and a worse ask, supports price-limited partial fills, exact cancellation of the second level, replacement and full fills that promote the next level. One operator aggregates makers. There is no bid queue or per-user priority. Base tokens enter on placement and return on cancellation or fills. Quote tokens enter at the crossed ask price.

Every amount and state input is an unsigned integer bounded by 1,000,000 on entry. Benchmarks stay within that envelope after every action. A valid write can exceed the next call's domain on other inputs. These bounds keep the reference arithmetic in range. Different backends retain different runtime checks.

## Comparison design

Each program uses a standalone build with the same fixture ID. The 40-byte account contains discriminator 42 and four little-endian u64 values. The instruction is tag 1 and four little-endian u64 arguments for operation, amount, limit and epoch. The runner starts each of three scales from an independent state. Subsequent transactions consume the previous result. Invalid arguments, unsigned accounts and failed settlement are excluded from CU rankings. Fast rejection and exact error codes may differ.

Rootbit uses the 0.8 compiler. C and raw Rust use direct loader offsets. Pinocchio uses lazy parsing. Anchor uses typed Accounts with a manual dispatcher. Quasar uses its program macro. TypeSOL emits C and uses an external adapter for exact lengths, account count and signer validation. Lean-SVM uses its own compiler. The hand-authored assembly shares the ELF writer and instruction encoder with Rootbit. The other implementations share generated expressions and Rust variants share transition code. Relative CU differences include validation, dispatch, arithmetic and serialization. The harness measures signed transactions locally, with no mainnet traffic, network fees or latency measurement.

## Replay

From defi with the private replay bundle, use stable Rust with rustup. Cargo may need to fetch locked packages initially. The source-only archive requires rebuilding the ELFs first.

~~~sh
sha256sum -c SHA256SUMS
bash run.sh > local.csv
diff -u results.csv local.csv
bash fuzz.sh 128 > local-differential.csv
diff -u differential.csv local-differential.csv
bash features.sh
python3 report.py > local.md
diff -u REPORT.md local.md
~~~

The differential check compares acceptance and all four output words with a separate Rust integer oracle including u128 AMM math. It uses a deterministic generator. The release run of 512 cases include out-of-range and extreme integers. Failures are compared by rejection only. Different error codes, traps and resource exhaustion are not distinguished by this oracle.

## Build all 36 executables

Follow the [suite setup](../suite/README.md) for platform tools v1.57, cargo toolchain, SDK headers, Quasar checkout, scratch Rust projects, TypeSOL 0.38.0 and Lean-SVM 5b2e20c. Use the same W variable and a scratch checkout. Lean 4.36.0 can be placed at $W/lean/full/lean-4.36.0-linux or selected on PATH.

~~~sh
python3 generate.py
python3 vectors.py > local-vectors.csv
diff -u vectors.csv local-vectors.csv
python3 hand.py
bash native.sh "$W"
bash lean.sh "$W"
for tool in anchor pinocchio rust quasar; do bash rust.sh "$W" "$tool"; done
~~~

Builds overwrite generated sources and binaries. The Rust and Lean scripts reuse scratch source directories, so run them sequentially with the older suite. Validate against SHA256SUMS before claiming byte-level reproducibility.
