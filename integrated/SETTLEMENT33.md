# Signed settlement replay for Rootbit 3.3

The [arithmetic study](../compare/full.root) uses a single owned output account. A finance dispatcher cannot stand in for the signed settlement programs. The pinned [Sated backend](https://github.com/TheTradoor/Sated/blob/6dd8765/docs/sbpf.md) documents this ABI constraint. The [full Crust submission](https://github.com/SrMessiSOL/rootbit/pull/5) covers the 14 arithmetic selectors. Neither submission included the four settlement ELFs. The [signed report](../compare/signed33.json) records missing participants separately from the measured rankings.

## Replay

Prepare the [integration fixtures](README.md), then run these commands from the repository root with Bash 4 or later.

```sh
cargo +stable fetch --locked --manifest-path defi/harness/Cargo.toml
out=$(mktemp -d)
bash integrated/replay33.sh "$out"
git diff --exit-code -- compare/signed33.json docs/signed33.js
```

Seed 560033 generates 10,000 cases per action. For each signed success, the [LiteSVM harness](../defi/harness/examples/integrated.rs) checks two token invocations, token balances and position state. Six negative cases cover slippage, failure of the second transfer, wrong PDA, wrong mint, missing signer and zero amount. Each must fail and roll back. Liquidation has two additional rejection cases and only runs on Rootbit. It is excluded from rankings.

## Add Crust or Sated

Build four self-contained sBPF programs from the implementation being compared, one per action. Include the build commands, source revision and hashes for review. An adapter that delegates settlement to another language would change the scope. Each program must perform its own signer, PDA and token checks, arithmetic, state update and both SPL Token transfers. Use the [swap](swap.root), [stake](stake.root), [repayment](repay.root) and [fill](fill.root) fixtures for the exact account order and behavior. Each instruction consists of three little-endian u64 words holding tag 1, amount and minimum payout.

Generate this manifest in each build directory after reviewing the sources and artifacts.

```sh
sha256sum swap.so stake.so repay.so fill.so > SHA256SUMS
```

From the repository root set either or both paths. Unset variables omit the corresponding port.

```sh
export CRUST_SETTLEMENT=/path/to/crust-build
export SATED_SETTLEMENT=/path/to/sated-build
bash integrated/replay33.sh "$(mktemp -d)"
```

This replaces the local JSON and dashboard data. Review dashboard labels before publishing an expanded comparison. The script checks the copied files against the supplied manifest, which establishes consistency only. A manifest alone cannot establish language provenance. The validator checks fixture digest, paired identifiers, matching PDA bumps and payouts, positive CU and ELF lengths. Incomplete submissions fail the run.
