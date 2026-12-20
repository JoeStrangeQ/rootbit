# Signed DeFi stress tests

[Results](stress/REPORT.md) · [Binary hashes](stress/inputs.sha256) · [Generator](stress.py)

The same 10,000 synthetic cases per operation exercise swaps, staking, loan repayment and order fills across nine implementations in LiteSVM. Cases include high ratios and near-complete repayments and fills. Each success uses a signed transaction, PDA checks and two SPL Token CPIs. Six negative cases per success check failure and rollback. The pinned Rattle backend cannot run this multi-account CPI workload.

[Liquidation](liquidate.root) adds 10,000 independent Rootbit cases with eight negative checks per success, including healthy positions and excessive repayments. The fixture uses normalized collateral units, an 80% debt threshold, a 50% close cap and a 5% bonus. It reuses the fixture signer and has no external price oracle. This is a local model with synthetic accounts. It does not implement a permissionless lending protocol. Liquidation is excluded from paired aggregates.

Prepare external programs as in [the integration guide](README.md). From the repository root run

```sh
cargo +stable fetch --locked --manifest-path defi/harness/Cargo.toml
scratch=$(mktemp -d)
bash integrated/extended.sh "$scratch"
python3 compare/extended.py signed "$scratch" > "$scratch/summary.json"
cmp "$scratch/summary.json" compare/extended-signed.json
python3 integrated/stress_report.py
git diff --exit-code -- integrated/stress/REPORT.md docs/stress.js
```

The v2.3 replay reuses the v2.3 development seed (230005). All 360,000
paired successes include two token transfers. Liquidation adds 10,000
Rootbit-only successes. The harness checks 2,240,000 rejected transactions
and rollback. These are local simulations.
