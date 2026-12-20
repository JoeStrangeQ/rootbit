# Signed DeFi stress tests

[Results](stress/REPORT.md) · [Binary hashes](stress/inputs.sha256) · [Generator](stress.py)

The same 1,000 synthetic cases per operation exercise swaps, staking, loan repayment and order fills across nine implementations in LiteSVM. Cases include high ratios and near-complete repayments and fills. Each success uses a signed transaction, PDA checks and two SPL Token CPIs. Six negative cases per success check failure and rollback. The pinned Rattle backend cannot run this multi-account CPI workload.

[Liquidation](liquidate.root) adds 1,000 independent Rootbit cases with eight negative checks per success, including healthy positions and excessive repayments. The fixture uses normalized collateral units, an 80% debt threshold, a 50% close cap and a 5% bonus. It reuses the fixture signer and has no external price oracle. This is a local model with synthetic accounts. It does not implement a permissionless lending protocol. Liquidation is excluded from paired aggregates.

Prepare external programs as in [the integration guide](README.md). From the repository root run

```sh
mkdir -p integrated/bin/rootbit
for p in integrated/*.root; do
  python3 rootbit.py "$p" -o "integrated/bin/rootbit/$(basename "$p" .root).so"
done
(cd integrated && sha256sum -c stress/inputs.sha256)
cargo +stable fetch --locked --manifest-path defi/harness/Cargo.toml
python3 integrated/stress.py
python3 integrated/stress_report.py
```
