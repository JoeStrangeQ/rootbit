# Randomized integrated benchmark

Seed 150031. Each implementation ran 1000 inputs per action. Each input included one successful settlement and six rejection checks. Lower CU is better. Each case has equal weight.

| Implementation | Swap | Stake | Repay | Fill | Mean | P95 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rootbit 1.5 | 3,107.14 | 3,115.04 | 3,123.51 | 3,133.97 | 3,119.91 | 4089 | 6692 |
| Handwritten sBPF | 3,112.14 | 3,122.04 | 3,129.51 | 3,138.97 | 3,125.66 | 4094 | 6697 |
| Quasar | 3,351.92 | 3,361.75 | 3,366.22 | 3,377.64 | 3,364.39 | 4331 | 6919 |
| Optimized C | 3,426.39 | 3,434.27 | 3,441.75 | 3,457.20 | 3,439.90 | 4412 | 7005 |
| TypeSOL | 3,845.43 | 3,854.26 | 3,861.72 | 3,872.15 | 3,858.39 | 4825 | 7412 |
| Optimized Rust | 5,643.00 | 5,713.50 | 5,739.50 | 5,776.00 | 5,718.00 | 10203 | 22206 |
| Lean-SVM | 5,859.00 | 5,922.50 | 5,954.50 | 5,988.00 | 5,931.00 | 10414 | 22422 |
| Pinocchio | 6,030.00 | 6,096.50 | 6,125.50 | 6,161.00 | 6,103.25 | 10586 | 22593 |
| Anchor | 8,495.00 | 8,556.50 | 8,587.50 | 8,622.00 | 8,565.25 | 13047 | 25058 |

Rootbit won 4000 of 4000 paired cases and tied 0. Mean assembly minus Rootbit was 5.75 CU (0.18%).

Observed bumps ranged from 243 through 255. P95 uses nearest rank. Each implementation executed the same cases with two direct token CPIs per success.

See [fixtures](cases.csv), [measurements](results.csv) and [method](../README.md). These are preinitialized paths in LiteSVM. Competitor binaries were retained from v1.4. This comparison does not establish a general speed advantage over assembly.
