# Rootbit 2.4 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

10,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, compact errors

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.4 | 45.492 | 45.0 | 48 | 49 | 599 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.051 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.229 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.260 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.245 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.229 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.945 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.463 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 45.492 | 64.442 |
| add | 43.000 | 62.000 |
| multiply | 44.000 | 61.000 |
| divide | 45.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 43.000 | 62.000 |
| union | 44.000 | 61.000 |
| toggle | 45.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.495 | 62.000 |
| maximum | 43.499 | 61.000 |
| distance | 45.504 | 61.496 |
| cap sum | 46.165 | 63.835 |
| constant product out | 45.000 | 68.000 |
| fee in bps | 45.000 | 64.000 |
| gross up | 48.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 43.000 | 62.000 |
| debit floor | 45.000 | 66.506 |
| interest | 47.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 45.000 | 66.000 |
| round up shares | 48.000 | 68.000 |
| linear vesting | 45.989 | 61.967 |
| split remainder | 44.000 | 64.000 |
| mean | 45.000 | 65.000 |
| weighted mean | 49.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 45.000 | 68.000 |
| health threshold | 46.251 | 64.498 |
| reserve shortfall | 47.842 | 66.842 |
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
| minimum | 42.495 | 44.010 |
| maximum | 43.499 | 45.001 |
| distance | 45.504 | 47.496 |
| cap sum | 46.165 | 47.670 |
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
| linear vesting | 45.989 | 46.483 |
| split remainder | 44.000 | 46.000 |
| mean | 45.000 | 46.000 |
| weighted mean | 49.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 45.000 | 46.000 |
| health threshold | 46.251 | 48.498 |
| reserve shortfall | 47.842 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, default error codes

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.4 | 44.899 | 44.0 | 48 | 48 | 736 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.051 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.229 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.260 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.245 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.229 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.945 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.463 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 44.899 | 64.442 |
| add | 42.000 | 62.000 |
| multiply | 43.000 | 61.000 |
| divide | 44.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 42.000 | 62.000 |
| union | 43.000 | 61.000 |
| toggle | 44.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.495 | 62.000 |
| maximum | 43.499 | 61.000 |
| distance | 45.504 | 61.496 |
| cap sum | 46.165 | 63.835 |
| constant product out | 44.000 | 68.000 |
| fee in bps | 44.000 | 64.000 |
| gross up | 47.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 42.000 | 62.000 |
| debit floor | 44.502 | 66.506 |
| interest | 46.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 43.000 | 66.000 |
| round up shares | 46.000 | 68.000 |
| linear vesting | 45.495 | 61.967 |
| split remainder | 44.000 | 64.000 |
| mean | 44.000 | 65.000 |
| weighted mean | 48.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 44.000 | 68.000 |
| health threshold | 46.251 | 64.498 |
| reserve shortfall | 47.842 | 66.842 |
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
| minimum | 42.495 | 44.010 |
| maximum | 43.499 | 45.001 |
| distance | 45.504 | 47.496 |
| cap sum | 46.165 | 47.670 |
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
| linear vesting | 45.495 | 46.483 |
| split remainder | 44.000 | 46.000 |
| mean | 44.000 | 46.000 |
| weighted mean | 48.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 44.000 | 46.000 |
| health threshold | 46.251 | 48.498 |
| reserve shortfall | 47.842 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.4 (signed) | 47.492 | 47.0 | 50 | 51 | 615 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 47.492 | 64.442 |
| add | 45.000 | 62.000 |
| multiply | 46.000 | 61.000 |
| divide | 47.000 | 63.000 |
| remainder | 46.000 | 64.000 |
| intersection | 45.000 | 62.000 |
| union | 46.000 | 61.000 |
| toggle | 47.000 | 60.000 |
| select bits | 50.000 | 64.000 |
| minimum | 44.495 | 62.000 |
| maximum | 45.499 | 61.000 |
| distance | 47.504 | 61.496 |
| cap sum | 48.165 | 63.835 |
| constant product out | 47.000 | 68.000 |
| fee in bps | 47.000 | 64.000 |
| gross up | 50.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 45.000 | 62.000 |
| debit floor | 47.000 | 66.506 |
| interest | 49.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 47.000 | 66.000 |
| round up shares | 50.000 | 68.000 |
| linear vesting | 47.989 | 61.967 |
| split remainder | 46.000 | 64.000 |
| mean | 47.000 | 65.000 |
| weighted mean | 51.000 | 72.000 |
| squared norm | 50.000 | 65.000 |
| moving average | 48.000 | 64.000 |
| utilization | 47.000 | 68.000 |
| health threshold | 48.251 | 64.498 |
| reserve shortfall | 49.842 | 66.842 |
| haircut | 49.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.4 | 136.178 | 95.5 | 319 | 324 | 7,288 |
| Rattle | 621.405 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 136.178 | 621.405 |
| Wallet allowance | 81.914 | 269.374 |
| Receipt claim | 81.000 | 437.000 |
| Input-fee swap | 191.874 | 888.944 |
| Output-fee swap | 190.808 | 891.928 |
| Add liquidity | 137.017 | 811.509 |
| Remove liquidity | 81.000 | 432.000 |
| Pump purchase | 318.587 | 1862.975 |
| Fee schedule | 136.422 | 353.397 |
| Vesting | 70.159 | 124.927 |
| Vault coverage | 73.000 | 142.000 |

## 14 financial and validator calculations

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.4 | 238.050 | 130.0 | 488 | 2703 | 10,216 |
| Lean-SVM | 423.324 | 281.0 | 937 | 4739 | 20,904 |
| Optimized Rust | 740.304 | 272.0 | 2274 | 13587 | 14,824 |
| Optimized C | 749.597 | 268.0 | 2268 | 13713 | 15,792 |
| Quasar | 760.222 | 293.0 | 2290 | 13605 | 16,240 |
| Pinocchio | 776.020 | 305.0 | 2330 | 13669 | 15,392 |
| Rattle | 833.916 | 295.0 | 2285 | 13857 | 18,104 |
| TypeSOL | 846.455 | 352.0 | 2522 | 13197 | 28,136 |
| Handwritten sBPF | 993.252 | 710.0 | 2722 | 16232 | 11,288 |
| Anchor | 1946.127 | 1476.5 | 3484 | 14842 | 87,944 |

Rootbit used fewer mean CU than Rattle in 14 of 14 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 238.050 | 833.916 |
| Wallet allowance | 112.253 | 281.543 |
| Receipt claim | 233.596 | 990.294 |
| Input-fee swap | 416.151 | 1238.541 |
| Output-fee swap | 418.848 | 1243.299 |
| Add liquidity | 471.766 | 2090.628 |
| Remove liquidity | 251.651 | 1100.880 |
| Pump purchase | 465.661 | 1926.568 |
| Fee schedule | 465.533 | 2055.625 |
| Vesting | 67.845 | 143.540 |
| Vault coverage | 68.000 | 142.000 |
| Rent transition | 73.743 | 105.701 |
| Compute budget | 95.303 | 118.774 |
| Leader priority | 120.500 | 138.000 |
| Block admission | 71.852 | 99.430 |

Against handwritten sBPF by mean CU, Rootbit won 14, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 238.050 | 993.252 |
| Wallet allowance | 112.253 | 415.119 |
| Receipt claim | 233.596 | 1170.920 |
| Input-fee swap | 416.151 | 2068.314 |
| Output-fee swap | 418.848 | 2054.908 |
| Add liquidity | 471.766 | 2565.686 |
| Remove liquidity | 251.651 | 1326.845 |
| Pump purchase | 465.661 | 1522.294 |
| Fee schedule | 465.533 | 2106.649 |
| Vesting | 67.845 | 73.360 |
| Vault coverage | 68.000 | 71.000 |
| Rent transition | 73.743 | 107.322 |
| Compute budget | 95.303 | 119.307 |
| Leader priority | 120.500 | 216.000 |
| Block admission | 71.852 | 87.806 |
