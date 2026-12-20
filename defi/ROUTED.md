# Internal settlement through a common adapter

LiteSVM 0.18.1. One instruction invokes a shared C adapter. The adapter calls the selected market program and derives both token movements from its state changes. Each nonzero movement calls that implementation's vault and then SPL Token at depth three. The client supplies market parameters only. Withdrawals use PDA signatures. Each row uses the same adapter binary and deterministic payer. The byte column in the raw CSV counts the market and one distinct vault ELF, excluding the common adapter.

The adapter reads AMM reserve changes, staking and lending principal and reserve changes, or aggregate ask quantity changes and the prior best price. Book fills are bounded to a billion units and price ticks. The harness checks every resulting ledger, SPL balance, nested transfer count, invalid action and a failed settlement per sequence. The initial market is signed by an operator. These preconfigured benchmark fixtures allow direct component calls outside the adapter and do not enforce a production access policy.

Rebuild the shared adapter with bash defi/router-build.sh using the toolchain in suite/clang.sh. Replay using ROOTBIT_ROUTED=1 bash defi/custody.sh > defi/routed.csv and python3 defi/custody_report.py --routed. Other implementations reuse the 0.9 binaries. Each mean weights the 45 vectors equally. Lower CU is better.

| Implementation | AMM | Staking | Lending | Book | Mean CU |
|---|---:|---:|---:|---:|---:|
| Handwritten sBPF | 7,013.50 | 4,236.00 | 4,231.25 | 5,178.17 | 4,981.93 |
| Rootbit 1.0 RC | 7,032.50 | 4,243.00 | 4,238.50 | 5,184.33 | 4,990.27 |
| Optimized C | 7,348.50 | 4,399.00 | 4,394.25 | 5,394.17 | 5,189.07 |
| Quasar | 7,359.50 | 4,420.33 | 4,415.00 | 5,412.33 | 5,207.60 |
| TypeSOL | 8,200.50 | 4,860.33 | 4,851.25 | 5,984.00 | 5,752.73 |
| Optimized Rust | 9,625.50 | 5,534.33 | 5,531.00 | 6,913.67 | 6,630.67 |
| Lean-SVM | 9,879.00 | 5,678.00 | 5,672.75 | 7,090.00 | 6,801.53 |
| Pinocchio | 9,962.50 | 5,705.33 | 5,702.75 | 7,139.83 | 6,846.07 |
| Anchor | 14,173.00 | 8,357.67 | 8,359.75 | 10,314.83 | 9,916.47 |
These totals include all adapter and CPI costs. For the separate client-composed path see [custody](CUSTODY.md).

Against Handwritten sBPF, Rootbit wins 3 and ties 3 of 45 transactions.

Against Optimized C, Rootbit wins 45 and ties 0 of 45 transactions.
