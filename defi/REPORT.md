# Rootbit 0.9 DeFi measurements

Each entry is mean transaction CU in LiteSVM 0.18.1. Lower is better. Each implementation ran 15 actions at three scales. The overall mean gives equal weight to each action. The first four columns measure the signed program instruction alone. Settlement adds one or two classic SPL Token transfers to the same transaction. See [workload definitions and limitations](README.md).

| Implementation | AMM | Staking | Lending | Order book | Program mean | Settled mean |
|---|---:|---:|---:|---:|---:|---:|
| Handwritten sBPF | 65.50 | 58.67 | 54.25 | 53.50 | 56.33 | 152.60 |
| Rootbit 0.9 | 74.50 | 59.67 | 56.50 | 54.00 | 58.53 | 154.80 |
| Optimized C | 84.50 | 64.00 | 59.25 | 58.50 | 63.27 | 159.53 |
| Optimized Rust | 90.50 | 64.67 | 60.50 | 63.17 | 66.40 | 162.67 |
| Pinocchio | 103.50 | 74.33 | 70.25 | 72.67 | 76.47 | 172.73 |
| Lean-SVM | 93.00 | 80.33 | 76.75 | 74.67 | 78.80 | 175.07 |
| Quasar | 118.50 | 94.67 | 91.50 | 94.17 | 96.80 | 193.07 |
| TypeSOL | 126.50 | 118.33 | 111.25 | 110.33 | 114.33 | 210.60 |
| Anchor | 1,199.00 | 1,171.33 | 1,169.75 | 1,168.83 | 1,173.60 | 1,269.87 |

## Program alone by action

| Action | Handwritten sBPF | Rootbit 0.9 | Optimized C | Optimized Rust | Pinocchio | Lean-SVM | Quasar | TypeSOL | Anchor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amm / swap_a | 66.00 | 75.00 | 84.00 | 90.00 | 102.00 | 90.00 | 117.00 | 126.00 | 1199.00 |
| amm / swap_b | 65.00 | 74.00 | 85.00 | 91.00 | 105.00 | 96.00 | 120.00 | 127.00 | 1199.00 |
| staking / stake | 58.00 | 58.00 | 63.00 | 64.00 | 73.00 | 78.00 | 94.00 | 116.00 | 1170.00 |
| staking / claim | 60.00 | 61.00 | 67.00 | 67.00 | 76.00 | 82.00 | 97.00 | 119.00 | 1173.00 |
| staking / unstake | 58.00 | 60.00 | 62.00 | 63.00 | 74.00 | 81.00 | 93.00 | 120.00 | 1171.00 |
| lending / deposit | 54.00 | 52.00 | 59.00 | 60.00 | 68.00 | 73.00 | 91.00 | 111.00 | 1168.00 |
| lending / borrow | 55.00 | 59.00 | 61.00 | 62.00 | 73.00 | 77.00 | 93.00 | 113.00 | 1171.00 |
| lending / repay | 53.00 | 54.00 | 57.00 | 58.00 | 68.00 | 77.00 | 89.00 | 109.00 | 1167.00 |
| lending / withdraw | 55.00 | 61.00 | 60.00 | 62.00 | 72.00 | 80.00 | 93.00 | 112.00 | 1173.00 |
| book / place | 55.00 | 52.00 | 58.00 | 64.00 | 73.00 | 73.00 | 95.00 | 109.00 | 1168.00 |
| book / second | 52.00 | 53.00 | 59.00 | 63.00 | 73.00 | 74.00 | 94.00 | 111.00 | 1170.00 |
| book / partial | 52.00 | 53.00 | 56.00 | 62.00 | 72.00 | 75.00 | 93.00 | 109.00 | 1167.00 |
| book / cancel | 54.00 | 55.00 | 58.00 | 63.00 | 72.00 | 75.00 | 94.00 | 110.00 | 1169.00 |
| book / replace | 52.00 | 53.00 | 59.00 | 63.00 | 73.00 | 74.00 | 94.00 | 111.00 | 1170.00 |
| book / fill | 56.00 | 58.00 | 61.00 | 64.00 | 73.00 | 77.00 | 95.00 | 112.00 | 1169.00 |

## With settlement by action

| Action | Handwritten sBPF | Rootbit 0.9 | Optimized C | Optimized Rust | Pinocchio | Lean-SVM | Quasar | TypeSOL | Anchor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amm / swap_a | 218.00 | 227.00 | 236.00 | 242.00 | 254.00 | 242.00 | 269.00 | 278.00 | 1351.00 |
| amm / swap_b | 217.00 | 226.00 | 237.00 | 243.00 | 257.00 | 248.00 | 272.00 | 279.00 | 1351.00 |
| staking / stake | 134.00 | 134.00 | 139.00 | 140.00 | 149.00 | 154.00 | 170.00 | 192.00 | 1246.00 |
| staking / claim | 136.00 | 137.00 | 143.00 | 143.00 | 152.00 | 158.00 | 173.00 | 195.00 | 1249.00 |
| staking / unstake | 134.00 | 136.00 | 138.00 | 139.00 | 150.00 | 157.00 | 169.00 | 196.00 | 1247.00 |
| lending / deposit | 130.00 | 128.00 | 135.00 | 136.00 | 144.00 | 149.00 | 167.00 | 187.00 | 1244.00 |
| lending / borrow | 131.00 | 135.00 | 137.00 | 138.00 | 149.00 | 153.00 | 169.00 | 189.00 | 1247.00 |
| lending / repay | 129.00 | 130.00 | 133.00 | 134.00 | 144.00 | 153.00 | 165.00 | 185.00 | 1243.00 |
| lending / withdraw | 131.00 | 137.00 | 136.00 | 138.00 | 148.00 | 156.00 | 169.00 | 188.00 | 1249.00 |
| book / place | 131.00 | 128.00 | 134.00 | 140.00 | 149.00 | 149.00 | 171.00 | 185.00 | 1244.00 |
| book / second | 128.00 | 129.00 | 135.00 | 139.00 | 149.00 | 150.00 | 170.00 | 187.00 | 1246.00 |
| book / partial | 204.00 | 205.00 | 208.00 | 214.00 | 224.00 | 227.00 | 245.00 | 261.00 | 1319.00 |
| book / cancel | 130.00 | 131.00 | 134.00 | 139.00 | 148.00 | 151.00 | 170.00 | 186.00 | 1245.00 |
| book / replace | 128.00 | 129.00 | 135.00 | 139.00 | 149.00 | 150.00 | 170.00 | 187.00 | 1246.00 |
| book / fill | 208.00 | 210.00 | 213.00 | 216.00 | 225.00 | 229.00 | 247.00 | 264.00 | 1321.00 |

## Validation

The harness compared 405 committed transactions against expected state and token balances. It also required rejection of 405 invalid operations and 108 unsigned calls, and checked atomic rollback after 108 intentionally failed transfers. Each successful action was also simulated without settlement for isolated CU. No rejection CU contributes to the rankings.

[Raw measurements](results.csv) · [Input vectors](vectors.csv) · [Differential checks](differential.csv)
