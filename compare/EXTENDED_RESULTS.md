# Extended replay · v2.6

Each operation has 10,000 inputs. Lower CU is better. See [reproduction steps](EXTENDED.md).

## Finance and validator calculations

Rootbit placed first on 140,000 of 140,000 paired inputs. It tied for first on 0 and trailed on 0.

| Implementation | Mean CU | P95 | Maximum |
|---|---:|---:|---:|
| Rootbit | 232.781 | 488 | 2,258 |
| Lean-SVM | 424.142 | 937 | 3,991 |
| Optimized Rust | 742.066 | 2,274 | 11,571 |
| Optimized C | 751.405 | 2,269 | 11,694 |
| Sated | 752.523 | 2,293 | 12,133 |
| Quasar | 761.981 | 2,290 | 11,589 |
| Pinocchio | 777.789 | 2,330 | 11,651 |
| Rattle | 835.746 | 2,285 | 11,800 |
| TypeSOL | 848.136 | 2,522 | 11,694 |
| sBPF assembly | 995.974 | 2,721 | 13,197 |
| Anchor | 1,947.903 | 3,484 | 12,824 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Wallet allowance | 65.756 | Lean-SVM | 229.559 | 10,000 | 0 | 0 |
| Receipt claim | 233.034 | Lean-SVM | 408.392 | 10,000 | 0 | 0 |
| Input-fee swap | 415.400 | Lean-SVM | 821.770 | 10,000 | 0 | 0 |
| Output-fee swap | 417.861 | Lean-SVM | 814.732 | 10,000 | 0 | 0 |
| Add liquidity | 471.717 | Lean-SVM | 850.907 | 10,000 | 0 | 0 |
| Remove liquidity | 251.746 | Lean-SVM | 449.831 | 10,000 | 0 | 0 |
| Pump purchase | 463.642 | Lean-SVM | 650.034 | 10,000 | 0 | 0 |
| Fee schedule | 467.448 | Lean-SVM | 821.053 | 10,000 | 0 | 0 |
| Vesting | 65.800 | sBPF assembly | 73.305 | 10,000 | 0 | 0 |
| Vault coverage | 51.000 | Sated | 54.000 | 10,000 | 0 | 0 |
| Rent transition | 71.739 | Sated | 88.493 | 10,000 | 0 | 0 |
| Compute budget | 93.448 | Optimized C | 103.365 | 10,000 | 0 | 0 |
| Leader priority | 119.500 | Optimized C | 124.500 | 10,000 | 0 | 0 |
| Block admission | 70.849 | Sated | 85.557 | 10,000 | 0 | 0 |

Input SHA-256 `a8094c01559cba3a874af381e96dede8871158ed378f55d6d5b22b8e9ef683f2`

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
| Rootbit | 3,116.769 | 4,086 | 7,665 |
| sBPF assembly | 3,123.019 | 4,092 | 7,672 |
| Quasar | 3,361.769 | 4,329 | 7,888 |
| Optimized C | 3,437.269 | 4,405 | 7,976 |
| TypeSOL | 3,855.767 | 4,822 | 8,381 |
| Optimized Rust | 5,705.812 | 10,201 | 26,706 |
| Lean-SVM | 5,918.812 | 10,413 | 26,922 |
| Pinocchio | 6,091.062 | 10,586 | 27,093 |
| Anchor | 8,553.062 | 13,047 | 29,558 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Swap | 3,115.523 | sBPF assembly | 3,122.523 | 10,000 | 0 | 0 |
| Stake | 3,110.342 | sBPF assembly | 3,117.342 | 10,000 | 0 | 0 |
| Loan repayment | 3,121.836 | sBPF assembly | 3,127.836 | 10,000 | 0 | 0 |
| Order fill | 3,119.377 | sBPF assembly | 3,124.377 | 10,000 | 0 | 0 |
| Liquidation | 3,126.240 | Unpaired | — | — | — | — |

Input SHA-256 `cb38f63f8fc160258e18d7e2d8b0765b905ef2c3179ae858fe5110a790b1969b`
