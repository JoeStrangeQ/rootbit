# Single-program comparisons

[Results](REPORT.md) · [Inputs and assertions](../defi/harness/examples/integrated.rs) · [Example source](swap.root)

Each of the nine implementations has four separately built programs. One signed instruction calls one market program. It checks the user and the preconfigured per-user vault PDA, computes a quote, updates the ledger, takes payment and signs delivery. Both SPL Token transfers are internal CPIs. No common router or vault program participates. The simulator verifies both invocations at depth two. It checks the state field and all four balances. A shared Rust source module supplies inline validation and formulas to the four Rust variants. They use different entrypoint, account and CPI implementations. The handwritten assembly uses the same low-level instruction encoder and ELF writer as Rootbit, with its own instruction sequence, arithmetic and transfer code. TypeSOL uses its generated C plus an account-count check and curve syscall shim. Anchor uses derived Accounts and a manual dispatcher.

## Workloads

All balances are fixture units. Each trial starts with 100,000 inbound, 180,000 outbound and a state counter of 50,000. The counter has a different meaning in each program. The trade instruction carries discriminator 1, the amount and a minimum acceptable output. The harness sets the minimum to the independently calculated payout. It never passes a computed payout as a transfer argument.

* Swap uses a constant-product quote with 30 basis points deducted from the input. The ledger tracks cumulative fees.
* Stake exchanges a deposit for prefunded receipt tokens proportional to the existing share supply and reserve. It increments the supply counter.
* Repay releases collateral in proportion to principal repaid. It reduces outstanding debt.
* Fill buys from a single ask priced at ten units per lot. It decrements the remaining quantity and rejects fractional lots.

These are preinitialized transaction paths with bounded values and classic SPL Token. No order queue, rate accrual, receipt minting, multi-user pool initialization, oracle selection or permissionless custody lifecycle is measured. The programs use a signer-bound PDA. The same program ID per action and three deterministic signers give identical bumps across implementations. Amounts 1,000, 2,000 and 3,000 are paired with seeds 9, 10 and 11. This is a small deterministic sample. Changing the bump distribution or PDA search method can change results materially. The raw and framework Rust implementations differ in how they obtain PDAs. Quasar, C, assembly and Rootbit use optimized search paths. Reported CU includes the two token calls. No wall-clock performance is inferred.

Every valid transaction is accompanied by six rejected cases covering slippage, wrong PDA, wrong mint, unsigned user, zero input and a deliberately malformed native-token source with insufficient lamports. The last fixture forces the second transfer to fail after the first call. The harness verifies both calls and full rollback. The checks establish parity on these vectors only. Error codes and exhaustive validation coverage differ.

## Reproduction

From the repository root with all ELFs present, run the following. The offline script expects Cargo dependencies cached via cargo +stable fetch --locked --manifest-path defi/harness/Cargo.toml.

~~~sh
(cd integrated && sha256sum -c SHA256SUMS)
bash integrated/run.sh > /tmp/integrated.csv
diff -u integrated/results.csv /tmp/integrated.csv
python3 integrated/report.py | diff -u integrated/REPORT.md -
~~~

The source archive excludes ELF binaries. Run python3 tools/bootstrap.py for Rootbit. A single implementation can be selected with bash integrated/run.sh rootbit. To rebuild all nine, use the platform tools and setup in [suite](../suite/README.md) and [integration](../bench/REPRODUCE.md). W is the absolute external toolchain work directory. Use Solana platform-tools v1.57, the Solana 1.18.26 C headers, @typesol/cli 0.38.0 installed under W/tscli, Quasar b0de7db4cd271654a2dcf78807dd865e98e0b339 under W/quasar and Lean-SVM 5b2e20c21a541cbc9bd908e2ec41543d656b4dc7 under W/lean/app with Lean 4.36.0. The Rust scripts expect cached locked dependencies. The compiler flags and case-specific generation are recorded in the scripts.

~~~sh
cd integrated
python3 sources.py
python3 assembly.py
bash c.sh
bash ts.sh "$W"
bash rust.sh "$W"
bash lean.sh "$W"
~~~

## Version 1.3 measurement

We rebuilt all four Rootbit programs, compared their annotated and plain bytes, checked the 32 retained competitor binaries against the 1.2 manifest and reran all nine implementations twice. The two complete CSV files matched. No competitor was recompiled or retuned. The [verification procedure](../verified/README.md) records the Rootbit ELF hashes and proof ranges. The lead over the existing handwritten routines was 5 to 7 CU on the twelve cases. A different assembly schedule, workload or runtime could reverse that result.

## Version 1.5 randomized study

[Results](random/REPORT.md) · [Input vectors](random/cases.csv) · [Raw CSV](random/results.csv)

The fixed benchmark remains available. The randomized run samples 1,000 distinct 32-bit synthetic signer seeds per action using Python Random with seed 150031. Deposits range from 100 to 19,000 and fills use whole lots. The inbound balance varies from 50,000 to 500,000, outbound from 100,000 to 800,000 and initial state from 20,000 to 200,000. All ranges are inclusive. User balances and program IDs remain fixed. The 4,000 different cases per implementation include six expected failures each. Only successful transactions contribute to the mean. The runner checks both token calls and balances on success, rollback on rejection, and both calls on forced settlement failure.

From the repository root, rebuild the nine programs as described above, check the curated binaries and install the locked Rust dependencies before running the offline harness. The report checker only needs Python and the two committed CSVs.

~~~sh
python3 integrated/random_report.py
(cd integrated && sha256sum -c SHA256SUMS)
ROOTBIT_OUT=/tmp/rootbit-repeat python3 integrated/randomized.py
cmp integrated/random/results.csv /tmp/rootbit-repeat/results.csv
python3 integrated/random_report.py /tmp/rootbit-repeat
~~~

Set ROOTBIT_SEED and ROOTBIT_COUNT to change the trial, and use a fresh absolute ROOTBIT_OUT directory to preserve the reference files. The independent Python formula checker recomputes payouts using rational arithmetic and rejects incomplete, duplicate or mismatched rows. External reproduction requires a separate operator and machine. No independent attestation is claimed.

In v1.5 the release-mode harness maps each new seed to a synthetic 32-byte signer by repeating its low byte and replacing the first four bytes with the little-endian seed. Never fund these public fixtures. The old byte-sized fixed trial remains compatible. The local run used CARGO_PROFILE_RELEASE_OPT_LEVEL=2 and the same binaries as v1.4. The mean difference is constant within each action. Repeated cases do not represent independently authored programs.
