# Integrated settlement in LiteSVM

Each number is transaction CU. Lower is better. Each action averages three input and authority combinations. The overall mean weights all twelve observations equally. Each ELF performs its own validation, arithmetic, PDA handling and two direct SPL transfers. See the [method](README.md) and [raw measurements](results.csv).

| Implementation | Swap | Stake | Repay | Fill | Mean CU | Mean ELF bytes |
|---|---:|---:|---:|---:|---:|---:|
| Rootbit 1.5 | 2,798.00 | 3,004.67 | 2,899.33 | 3,117.00 | 2,954.75 | 4,398 |
| Handwritten sBPF | 2,803.00 | 3,011.67 | 2,905.33 | 3,122.00 | 2,960.50 | 4,268 |
| Quasar | 3,042.00 | 3,252.00 | 3,142.00 | 3,361.67 | 3,199.42 | 6,354 |
| Optimized C | 3,116.00 | 3,324.00 | 3,217.00 | 3,441.00 | 3,274.50 | 5,812 |
| TypeSOL | 3,536.00 | 3,744.33 | 3,637.67 | 3,856.00 | 3,693.50 | 8,674 |
| Optimized Rust | 4,206.00 | 5,203.00 | 4,699.00 | 5,701.00 | 4,952.25 | 5,782 |
| Lean-SVM | 4,422.00 | 5,412.00 | 4,914.00 | 5,913.00 | 5,165.25 | 5,308 |
| Pinocchio | 4,593.00 | 5,586.00 | 5,085.00 | 6,086.00 | 5,337.50 | 7,828 |
| Anchor | 7,058.00 | 8,046.00 | 7,547.00 | 8,547.00 | 7,799.50 | 60,554 |

Rootbit versus Handwritten sBPF has 12 wins and 0 ties in 12 cases. Mean difference -5.75 CU (-0.19%).

Rootbit versus Optimized C has 12 wins and 0 ties in 12 cases. Mean difference -319.75 CU (-9.76%).

Rootbit versus TypeSOL has 12 wins and 0 ties in 12 cases. Mean difference -738.75 CU (-20.00%).

Rootbit versus Lean-SVM has 12 wins and 0 ties in 12 cases. Mean difference -2210.50 CU (-42.80%).
