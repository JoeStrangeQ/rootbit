# Extended replay · v2.4

Each operation has 10,000 inputs. Lower CU is better. See [reproduction steps](EXTENDED.md).

## Finance and validator calculations

Rootbit placed first on 140,000 of 140,000 paired inputs. It tied for first on 0 and trailed on 0.

| Implementation | Mean CU | P95 | Maximum |
|---|---:|---:|---:|
| Rootbit | 238.050 | 488 | 2,703 |
| Lean-SVM | 423.324 | 937 | 4,739 |
| Optimized Rust | 740.304 | 2,274 | 13,587 |
| Optimized C | 749.597 | 2,268 | 13,713 |
| Quasar | 760.222 | 2,290 | 13,605 |
| Pinocchio | 776.020 | 2,330 | 13,669 |
| Rattle | 833.916 | 2,285 | 13,857 |
| TypeSOL | 846.455 | 2,522 | 13,197 |
| sBPF assembly | 993.252 | 2,722 | 16,232 |
| Anchor | 1,946.127 | 3,484 | 14,842 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Wallet allowance | 112.253 | Lean-SVM | 229.689 | 10,000 | 0 | 0 |
| Receipt claim | 233.596 | Lean-SVM | 407.214 | 10,000 | 0 | 0 |
| Input-fee swap | 416.151 | Lean-SVM | 819.150 | 10,000 | 0 | 0 |
| Output-fee swap | 418.848 | Lean-SVM | 815.026 | 10,000 | 0 | 0 |
| Add liquidity | 471.766 | Lean-SVM | 850.841 | 10,000 | 0 | 0 |
| Remove liquidity | 251.651 | Lean-SVM | 449.761 | 10,000 | 0 | 0 |
| Pump purchase | 465.661 | Lean-SVM | 650.063 | 10,000 | 0 | 0 |
| Fee schedule | 465.533 | Lean-SVM | 813.150 | 10,000 | 0 | 0 |
| Vesting | 67.845 | sBPF assembly | 73.360 | 10,000 | 0 | 0 |
| Vault coverage | 68.000 | sBPF assembly | 71.000 | 10,000 | 0 | 0 |
| Rent transition | 73.743 | Optimized C | 91.090 | 10,000 | 0 | 0 |
| Compute budget | 95.303 | Optimized C | 103.276 | 10,000 | 0 | 0 |
| Leader priority | 120.500 | Optimized C | 124.500 | 10,000 | 0 | 0 |
| Block admission | 71.852 | sBPF assembly | 87.806 | 10,000 | 0 | 0 |

Input SHA-256 `bdaaa9b194dd0ed14f7e780b890154afc9efaa3bbaaa3ed39c14150ad2f4b195`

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
| Rootbit | 3,116.402 | 4,086 | 7,659 |
| sBPF assembly | 3,122.652 | 4,092 | 7,666 |
| Quasar | 3,361.393 | 4,329 | 7,882 |
| Optimized C | 3,436.897 | 4,405 | 7,968 |
| TypeSOL | 3,855.396 | 4,822 | 8,374 |
| Optimized Rust | 5,704.087 | 10,201 | 26,703 |
| Lean-SVM | 5,917.087 | 10,413 | 26,912 |
| Pinocchio | 6,089.337 | 10,586 | 27,086 |
| Anchor | 8,551.337 | 13,047 | 29,546 |

| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |
|---|---:|---|---:|---:|---:|---:|
| Swap | 3,119.278 | sBPF assembly | 3,126.278 | 10,000 | 0 | 0 |
| Stake | 3,108.941 | sBPF assembly | 3,115.941 | 10,000 | 0 | 0 |
| Loan repayment | 3,116.829 | sBPF assembly | 3,122.829 | 10,000 | 0 | 0 |
| Order fill | 3,120.560 | sBPF assembly | 3,125.560 | 10,000 | 0 | 0 |
| Liquidation | 3,127.591 | Unpaired | — | — | — | — |

Input SHA-256 `4e15611d5441282216bdbcbfbd21ef852cf38b9fe0edf276685f13d0b8366da6`
