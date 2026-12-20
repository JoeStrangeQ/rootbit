# Program-enforced settlement

These Rootbit-only fixtures run against preconfigured pools. A user signs with an ordinary wallet. A canonical pool PDA for the two custody addresses signs delivery. The user never needs the pool's private key. Both transfers are performed inside the program and the entire transaction rolls back if delivery fails.

| Action | Input | Received | CU | Rejection cases |
|---|---:|---:|---:|---:|
| Constant-product swap | 100 | 90 | 2,847 | 8 |
| Full liquidation | 800 | 840 | 3,939 | 16 |
| Pyth-format liquidation | 800 | 840 | 3,278 | 20 |
| Ask fill | 100 | 10 | 2,833 | 10 |
| Staking share purchase | 100 | 100 | 2,833 | 9 |

Reproduce with bash protocols/run.sh from the repository root. Compare with [results.csv](results.csv). Each example is loaded independently in LiteSVM. These figures include both SPL CPIs. They cannot be directly compared with the [signed ledger benchmarks](../defi/REPORT.md).

* [Swap](swap.root) prices the output using the two on-chain balances and 30 bps fee with floor rounding. Each call trades in one direction.
* [Liquidation](liquidate.root) pins a price account and its owner in the pool, checks trading status, limits the price age to 20 slots and rejects future observations and confidence intervals wider than 1%. The adapter uses a fixed 32-byte four-u64 schema and a price scaled by one million, expressed per base unit of collateral. A position over 75% LTV at the high end of the interval can be fully repaid for a 5% bonus. Collateral paid rounds down at the high price and cannot exceed the pledged amount. This is a controlled oracle fixture. A separate example below replays captured Pyth updates.
* [Fill](fill.root) enforces a single configured ask price and remaining quantity. Payments accrue to the custody account. Maker withdrawal and matching queues are outside this example.
* [Stake](stake.root) exchanges stake for prefunded receipt tokens with floor rounding. It assumes a nonempty pool. Reward funding, receipt minting and redemption are outside the example.

These transaction paths need provisioned, trusted initial state. The tests construct it directly in the VM. There is no pool initialization, upgrade authority policy, automatic price posting, or full position lifecycle. The common account vector includes a feed and clock even when a path does not use the price. Do not deploy these examples to hold funds.

## PriceUpdateV2

[pyth.root](pyth.root) uses the [Pyth Receiver layout](https://github.com/pyth-network/pyth-crosschain/blob/main/target_chains/solana/pyth_solana_receiver_sdk/src/price_update.rs). Configure pool.provider with the trusted receiver and pool.oracle with the 32-byte feed ID. Use only feeds with exponent −6 and compatible token units. The program checks full verification, freshness against Clock, positive price and confidence. Tests use synthetic bytes. The price account must be supplied by the caller.

Run python3 protocols/pyth_snapshot.py ACCOUNT FEED_HEX for a read-only RPC check against the standard receiver and local time. This helper trusts the selected RPC. No live update was used to settle a transaction in the release tests.

## Public SOL/USD snapshots

Run python3 tools/bootstrap.py then python3 protocols/replay.py from the repository root. The two JSON files capture the [Pyth sponsored SOL/USD feed](https://docs.pyth.network/pro/sponsored-feeds) 7UVimffxr9ow1uXYxsr4LHAcV58mLzhmwaeKvJ1pjLiE and Clock in one getMultipleAccounts response per slot from the public Solana mainnet RPC. The script checks the configured owner, feed ID, time and slot. The replay loads the captured bytes into LiteSVM. [sol_usd.root](sol_usd.root) handles exponent −8 and assumes matching token decimals. The preconfigured fixture uses synthetic balances. No mainnet transaction was submitted.

At slot 483541780 the update was 52 seconds old and rejected. At slot 483541863 the update was 16 seconds old and accepted. Settlement used 2,940 CU, repaid 50,000 fixture units and returned 876. The historical samples test account decoding and time policy, not continuous availability or mainnet deployment.
