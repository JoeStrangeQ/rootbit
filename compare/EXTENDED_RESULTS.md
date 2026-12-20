# Extended replay · v2.5

Each operation has 10,000 inputs. Lower CU is better. See [reproduction steps](EXTENDED.md).

## Finance and validator calculations

Rootbit placed first on 140,000 of 140,000 paired inputs. It tied for first on 0 and trailed on 0.

| Implementation | Mean CU | P95 | Maximum |
|---|---:|---:|---:|
| Rootbit | 237.245 | 488 | 2,367 |
| Lean-SVM | 423.874 | 937 | 4,182 |
| Optimized Rust | 741.724 | 2,274 | 12,056 |
| Optimized C | 751.039 | 2,269 | 12,180 |
| Sated | 752.063 | 2,293 | 12,626 |
| Quasar | 761.639 | 2,290 | 12,074 |
| Pinocchio | 777.437 | 2,330 | 12,136 |
| Rattle | 835.423 | 2,285 | 12,387 |
| TypeSOL | 847.862 | 2,522 | 12,207 |
| sBPF assembly | 995.285 | 2,722 | 14,216 |
| Anchor | 1,947.550 | 3,484 | 13,311 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Wallet allowance | 112.268 | Lean-SVM | 229.579 | 10,000 | 0 | 0 |
| Receipt claim | 233.634 | Lean-SVM | 407.200 | 10,000 | 0 | 0 |
| Input-fee swap | 416.418 | Lean-SVM | 821.347 | 10,000 | 0 | 0 |
| Output-fee swap | 418.769 | Lean-SVM | 814.456 | 10,000 | 0 | 0 |
| Add liquidity | 471.798 | Lean-SVM | 850.847 | 10,000 | 0 | 0 |
| Remove liquidity | 251.881 | Lean-SVM | 450.014 | 10,000 | 0 | 0 |
| Pump purchase | 465.692 | Lean-SVM | 650.041 | 10,000 | 0 | 0 |
| Fee schedule | 468.676 | Lean-SVM | 819.125 | 10,000 | 0 | 0 |
| Vesting | 68.007 | sBPF assembly | 73.562 | 10,000 | 0 | 0 |
| Vault coverage | 53.000 | Sated | 54.000 | 10,000 | 0 | 0 |
| Rent transition | 73.721 | Sated | 88.490 | 10,000 | 0 | 0 |
| Compute budget | 95.211 | Optimized C | 103.234 | 10,000 | 0 | 0 |
| Leader priority | 120.500 | Optimized C | 124.500 | 10,000 | 0 | 0 |
| Block admission | 71.851 | Sated | 85.558 | 10,000 | 0 | 0 |

Input SHA-256 `9efd6a62061d39bcda875181901b6516611bc8c7f90e9a1c9c04f7196245d0db`

## v2.3 development sample · short power versus disabled

Compared with short power disabled, 848 cases got cheaper, 0 got more expensive and 139,152 stayed the same.

Rootbit placed first on 140,000 of 140,000 paired inputs. It tied for first on 0 and trailed on 0.

| Implementation | Mean CU | P95 | Maximum |
|---|---:|---:|---:|
| Rootbit | 238.360 | 487 | 2,574 |
| Lean-SVM | 424.136 | 937 | 4,535 |
| Optimized Rust | 742.706 | 2,274 | 12,911 |
| Optimized C | 752.042 | 2,269 | 13,031 |
| Quasar | 762.619 | 2,290 | 12,929 |
| Pinocchio | 778.436 | 2,331 | 12,989 |
| Rattle | 836.323 | 2,285 | 13,179 |
| TypeSOL | 848.946 | 2,522 | 12,585 |
| sBPF assembly | 995.988 | 2,721 | 15,528 |
| Anchor | 1,948.550 | 3,485 | 14,162 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Wallet allowance | 112.265 | Lean-SVM | 229.630 | 10,000 | 0 | 0 |
| Receipt claim | 233.989 | Lean-SVM | 407.862 | 10,000 | 0 | 0 |
| Input-fee swap | 416.534 | Lean-SVM | 822.365 | 10,000 | 0 | 0 |
| Output-fee swap | 418.826 | Lean-SVM | 814.529 | 10,000 | 0 | 0 |
| Add liquidity | 471.493 | Lean-SVM | 850.442 | 10,000 | 0 | 0 |
| Remove liquidity | 251.797 | Lean-SVM | 449.965 | 10,000 | 0 | 0 |
| Pump purchase | 465.702 | Lean-SVM | 650.041 | 10,000 | 0 | 0 |
| Fee schedule | 469.481 | Lean-SVM | 821.665 | 10,000 | 0 | 0 |
| Vesting | 67.676 | sBPF assembly | 73.150 | 10,000 | 0 | 0 |
| Vault coverage | 68.000 | sBPF assembly | 71.000 | 10,000 | 0 | 0 |
| Rent transition | 73.740 | Optimized C | 91.076 | 10,000 | 0 | 0 |
| Compute budget | 95.177 | Optimized C | 103.217 | 10,000 | 0 | 0 |
| Leader priority | 120.500 | Optimized C | 124.500 | 10,000 | 0 | 0 |
| Block admission | 71.854 | sBPF assembly | 87.808 | 10,000 | 0 | 0 |

Input SHA-256 `631221978f2f10750ccf89c51c06c0b7908528301d3350816bd45fa11ad218e0`

## v2.3 Fee schedule · unseen inputs with short power

Rootbit placed first on 10,000 of 10,000 paired inputs. It tied for first on 0 and trailed on 0.

| Implementation | Mean CU | P95 | Maximum |
|---|---:|---:|---:|
| Rootbit | 477.747 | 1,483 | 2,737 |
| Lean-SVM | 836.519 | 2,651 | 4,870 |
| Optimized Rust | 1,980.104 | 7,332 | 13,819 |
| TypeSOL | 1,997.576 | 7,374 | 13,970 |
| Quasar | 1,999.432 | 7,350 | 13,837 |
| Optimized C | 2,009.540 | 7,452 | 13,943 |
| Pinocchio | 2,018.020 | 7,410 | 13,899 |
| Rattle | 2,133.631 | 7,835 | 14,265 |
| sBPF assembly | 2,183.959 | 8,515 | 16,772 |
| Anchor | 3,191.743 | 8,583 | 15,074 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Fee schedule | 477.747 | Lean-SVM | 836.519 | 10,000 | 0 | 0 |

Input SHA-256 `d37e89e7663e18c762ed2156fc39e72fa0e320ffc217ee459e05d6f10519aed0`

## Signed DeFi transactions

Liquidation is shown separately and excluded from the paired aggregate.

Rootbit placed first on 40,000 of 40,000 paired inputs. It tied for first on 0 and trailed on 0.

| Implementation | Mean CU | P95 | Maximum |
|---|---:|---:|---:|
| Rootbit | 3,113.149 | 4,086 | 7,661 |
| sBPF assembly | 3,119.399 | 4,092 | 7,667 |
| Quasar | 3,358.146 | 4,329 | 7,880 |
| Optimized C | 3,433.641 | 4,405 | 7,969 |
| TypeSOL | 3,852.150 | 4,822 | 8,375 |
| Optimized Rust | 5,689.012 | 10,201 | 26,699 |
| Lean-SVM | 5,902.012 | 10,413 | 26,914 |
| Pinocchio | 6,074.262 | 10,586 | 27,085 |
| Anchor | 8,536.263 | 13,047 | 29,547 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Swap | 3,112.510 | sBPF assembly | 3,119.510 | 10,000 | 0 | 0 |
| Stake | 3,110.125 | sBPF assembly | 3,117.125 | 10,000 | 0 | 0 |
| Loan repayment | 3,109.905 | sBPF assembly | 3,115.905 | 10,000 | 0 | 0 |
| Order fill | 3,120.055 | sBPF assembly | 3,125.055 | 10,000 | 0 | 0 |
| Liquidation | 3,117.974 | Unpaired | — | — | — | — |

Input SHA-256 `1fc395b06b99f0d1c8b736e1909f72c5ec1277326902de8bc219e3cf728b4d62`
