# Rootbit 2.6 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

10,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, compact errors

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.6 | 45.492 | 45.0 | 48 | 49 | 599 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.053 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.230 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.261 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.443 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.246 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.229 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.946 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.465 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 45.492 | 64.443 |
| add | 43.000 | 62.000 |
| multiply | 44.000 | 61.000 |
| divide | 45.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 43.000 | 62.000 |
| union | 44.000 | 61.000 |
| toggle | 45.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.505 | 62.000 |
| maximum | 43.500 | 61.000 |
| distance | 45.493 | 61.507 |
| cap sum | 46.166 | 63.834 |
| constant product out | 45.000 | 68.000 |
| fee in bps | 45.000 | 64.000 |
| gross up | 48.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 43.000 | 62.000 |
| debit floor | 45.000 | 66.505 |
| interest | 47.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 45.000 | 66.000 |
| round up shares | 48.000 | 68.000 |
| linear vesting | 46.003 | 62.009 |
| split remainder | 44.000 | 64.000 |
| mean | 45.000 | 65.000 |
| weighted mean | 49.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 45.000 | 68.000 |
| health threshold | 46.254 | 64.493 |
| reserve shortfall | 47.833 | 66.833 |
| haircut | 47.000 | 67.000 |

Against handwritten sBPF by mean CU, Rootbit won 29, tied 3 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 45.492 | 46.739 |
| add | 43.000 | 44.000 |
| multiply | 44.000 | 45.000 |
| divide | 45.000 | 46.000 |
| remainder | 44.000 | 46.000 |
| intersection | 43.000 | 44.000 |
| union | 44.000 | 45.000 |
| toggle | 45.000 | 46.000 |
| select bits | 48.000 | 49.000 |
| minimum | 42.505 | 43.989 |
| maximum | 43.500 | 45.001 |
| distance | 45.493 | 47.507 |
| cap sum | 46.166 | 47.668 |
| constant product out | 45.000 | 46.000 |
| fee in bps | 45.000 | 46.000 |
| gross up | 48.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 43.000 | 44.000 |
| debit floor | 45.000 | 46.502 |
| interest | 47.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 45.000 | 45.000 |
| round up shares | 48.000 | 48.000 |
| linear vesting | 46.003 | 46.505 |
| split remainder | 44.000 | 46.000 |
| mean | 45.000 | 46.000 |
| weighted mean | 49.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 45.000 | 46.000 |
| health threshold | 46.254 | 48.493 |
| reserve shortfall | 47.833 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, default error codes

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.6 | 44.899 | 44.0 | 48 | 48 | 736 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.053 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.230 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.261 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.443 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.246 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.229 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.946 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.465 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 44.899 | 64.443 |
| add | 42.000 | 62.000 |
| multiply | 43.000 | 61.000 |
| divide | 44.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 42.000 | 62.000 |
| union | 43.000 | 61.000 |
| toggle | 44.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.505 | 62.000 |
| maximum | 43.500 | 61.000 |
| distance | 45.493 | 61.507 |
| cap sum | 46.166 | 63.834 |
| constant product out | 44.000 | 68.000 |
| fee in bps | 44.000 | 64.000 |
| gross up | 47.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 42.000 | 62.000 |
| debit floor | 44.502 | 66.505 |
| interest | 46.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 43.000 | 66.000 |
| round up shares | 46.000 | 68.000 |
| linear vesting | 45.502 | 62.009 |
| split remainder | 44.000 | 64.000 |
| mean | 44.000 | 65.000 |
| weighted mean | 48.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 44.000 | 68.000 |
| health threshold | 46.254 | 64.493 |
| reserve shortfall | 47.833 | 66.833 |
| haircut | 47.000 | 67.000 |

Against handwritten sBPF by mean CU, Rootbit won 32, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 44.899 | 46.739 |
| add | 42.000 | 44.000 |
| multiply | 43.000 | 45.000 |
| divide | 44.000 | 46.000 |
| remainder | 44.000 | 46.000 |
| intersection | 42.000 | 44.000 |
| union | 43.000 | 45.000 |
| toggle | 44.000 | 46.000 |
| select bits | 48.000 | 49.000 |
| minimum | 42.505 | 43.989 |
| maximum | 43.500 | 45.001 |
| distance | 45.493 | 47.507 |
| cap sum | 46.166 | 47.668 |
| constant product out | 44.000 | 46.000 |
| fee in bps | 44.000 | 46.000 |
| gross up | 47.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 42.000 | 44.000 |
| debit floor | 44.502 | 46.502 |
| interest | 46.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 43.000 | 45.000 |
| round up shares | 46.000 | 48.000 |
| linear vesting | 45.502 | 46.505 |
| split remainder | 44.000 | 46.000 |
| mean | 44.000 | 46.000 |
| weighted mean | 48.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 44.000 | 46.000 |
| health threshold | 46.254 | 48.493 |
| reserve shortfall | 47.833 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.6 (signed) | 47.492 | 47.0 | 50 | 51 | 615 |
| Rattle | 64.443 | 64.0 | 68 | 72 | 1,166 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 47.492 | 64.443 |
| add | 45.000 | 62.000 |
| multiply | 46.000 | 61.000 |
| divide | 47.000 | 63.000 |
| remainder | 46.000 | 64.000 |
| intersection | 45.000 | 62.000 |
| union | 46.000 | 61.000 |
| toggle | 47.000 | 60.000 |
| select bits | 50.000 | 64.000 |
| minimum | 44.505 | 62.000 |
| maximum | 45.500 | 61.000 |
| distance | 47.493 | 61.507 |
| cap sum | 48.166 | 63.834 |
| constant product out | 47.000 | 68.000 |
| fee in bps | 47.000 | 64.000 |
| gross up | 50.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 45.000 | 62.000 |
| debit floor | 47.000 | 66.505 |
| interest | 49.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 47.000 | 66.000 |
| round up shares | 50.000 | 68.000 |
| linear vesting | 48.003 | 62.009 |
| split remainder | 46.000 | 64.000 |
| mean | 47.000 | 65.000 |
| weighted mean | 51.000 | 72.000 |
| squared norm | 50.000 | 65.000 |
| moving average | 48.000 | 64.000 |
| utilization | 47.000 | 68.000 |
| health threshold | 48.254 | 64.493 |
| reserve shortfall | 49.833 | 66.833 |
| haircut | 49.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.6 | 136.213 | 95.5 | 319 | 324 | 7,288 |
| Rattle | 621.549 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 136.213 | 621.549 |
| Wallet allowance | 81.949 | 269.353 |
| Receipt claim | 81.000 | 437.000 |
| Input-fee swap | 191.841 | 888.942 |
| Output-fee swap | 190.852 | 891.940 |
| Add liquidity | 136.998 | 811.499 |
| Remove liquidity | 81.000 | 432.000 |
| Pump purchase | 318.547 | 1862.899 |
| Fee schedule | 136.864 | 355.128 |
| Vesting | 70.077 | 124.732 |
| Vault coverage | 73.000 | 142.000 |

## 14 financial and validator calculations

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.6 | 232.781 | 128.5 | 488 | 2258 | 10,304 |
| Lean-SVM | 424.142 | 281.0 | 937 | 3991 | 20,904 |
| Optimized Rust | 742.066 | 272.0 | 2274 | 11571 | 14,824 |
| Optimized C | 751.405 | 268.0 | 2269 | 11694 | 15,792 |
| Sated | 752.523 | 285.0 | 2293 | 12133 | 15,672 |
| Quasar | 761.981 | 293.0 | 2290 | 11589 | 16,240 |
| Pinocchio | 777.789 | 305.0 | 2330 | 11651 | 15,392 |
| Rattle | 835.746 | 295.0 | 2285 | 11800 | 18,104 |
| TypeSOL | 848.136 | 352.0 | 2522 | 11694 | 28,136 |
| Handwritten sBPF | 995.974 | 710.0 | 2721 | 13197 | 11,288 |
| Anchor | 1947.903 | 1476.5 | 3484 | 12824 | 87,944 |

Rootbit used fewer mean CU than Rattle in 14 of 14 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 232.781 | 835.746 |
| Wallet allowance | 65.756 | 281.524 |
| Receipt claim | 233.034 | 992.194 |
| Input-fee swap | 415.400 | 1239.384 |
| Output-fee swap | 417.861 | 1243.622 |
| Add liquidity | 471.717 | 2089.169 |
| Remove liquidity | 251.746 | 1101.391 |
| Pump purchase | 463.642 | 1926.225 |
| Fee schedule | 467.448 | 2079.681 |
| Vesting | 65.800 | 143.313 |
| Vault coverage | 51.000 | 142.000 |
| Rent transition | 71.739 | 105.680 |
| Compute budget | 93.448 | 118.829 |
| Leader priority | 119.500 | 138.000 |
| Block admission | 70.849 | 99.425 |

Against handwritten sBPF by mean CU, Rootbit won 14, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 232.781 | 995.974 |
| Wallet allowance | 65.756 | 415.185 |
| Receipt claim | 233.034 | 1174.825 |
| Input-fee swap | 415.400 | 2079.152 |
| Output-fee swap | 417.861 | 2054.465 |
| Add liquidity | 471.717 | 2565.170 |
| Remove liquidity | 251.746 | 1327.214 |
| Pump purchase | 463.642 | 1522.250 |
| Fee schedule | 467.448 | 2130.481 |
| Vesting | 65.800 | 73.305 |
| Vault coverage | 51.000 | 71.000 |
| Rent transition | 71.739 | 107.315 |
| Compute budget | 93.448 | 119.473 |
| Leader priority | 119.500 | 216.000 |
| Block admission | 70.849 | 87.801 |
