# Composed PDA custody benchmark

LiteSVM 0.18.1, 15 actions at three scales. Each transaction executes the selected implementation's signed market instruction and one vault instruction per nonzero token flow. Two instances of its vault ELF hold separate mint balances. Deposits use the user signature and withdrawals use PDA signatures. The harness checks nested SPL calls, market data, vault ledgers, wallet balances and failed transaction rollback.

The client supplies flows from vectors.csv. The market does not enforce the vault legs. This measures transaction composition, not a trustless exchange. Programs use preinitialized fixtures. PDA search costs depend on seeds. The same deterministic payer and program IDs are used across implementations. Comparison binaries are reused from 0.9. Means weight each vector equally. Lower is better.

Run bash defi/custody.sh > defi/custody.csv from the replay tree and python3 defi/custody_report.py to regenerate this table. The source archive requires rebuilding external ELFs first.


| Implementation | AMM | Staking | Lending | Book | Mean CU |
|---|---:|---:|---:|---:|---:|
| Handwritten sBPF | 3,312.50 | 1,682.33 | 1,677.75 | 2,218.00 | 2,112.73 |
| Rootbit 1.0 RC | 3,331.50 | 1,689.33 | 1,685.00 | 2,224.17 | 2,121.07 |
| Optimized C | 3,646.50 | 1,845.00 | 1,840.25 | 2,433.17 | 2,319.20 |
| Quasar | 3,658.50 | 1,866.67 | 1,861.50 | 2,452.17 | 2,338.40 |
| TypeSOL | 4,499.50 | 2,306.67 | 2,297.75 | 3,023.83 | 2,883.53 |
| Optimized Rust | 5,924.50 | 2,980.67 | 2,977.50 | 3,953.50 | 3,761.47 |
| Lean-SVM | 6,178.00 | 3,124.33 | 3,119.25 | 4,129.83 | 3,932.33 |
| Pinocchio | 6,261.50 | 3,151.67 | 3,149.25 | 4,179.67 | 3,976.87 |
| Anchor | 10,470.00 | 5,803.00 | 5,805.25 | 7,353.33 | 7,046.00 |

Against Handwritten sBPF, Rootbit wins 3 and ties 3 of 45 transactions.

Against Optimized C, Rootbit wins 45 and ties 0 of 45 transactions.
