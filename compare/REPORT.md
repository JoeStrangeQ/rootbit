# Rootbit 2.3 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

10,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, compact errors

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.3 | 45.492 | 45.0 | 48 | 49 | 599 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.051 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.229 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.260 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.244 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.229 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.944 | 98.0 | 103 | 104 | 2,137 |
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
| minimum | 42.501 | 62.000 |
| maximum | 43.502 | 61.000 |
| distance | 45.504 | 61.496 |
| cap sum | 46.168 | 63.832 |
| constant product out | 45.000 | 68.000 |
| fee in bps | 45.000 | 64.000 |
| gross up | 48.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 43.000 | 62.000 |
| debit floor | 45.000 | 66.492 |
| interest | 47.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 45.000 | 66.000 |
| round up shares | 48.000 | 68.000 |
| linear vesting | 46.000 | 62.000 |
| split remainder | 44.000 | 64.000 |
| mean | 45.000 | 65.000 |
| weighted mean | 49.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 45.000 | 68.000 |
| health threshold | 46.253 | 64.494 |
| reserve shortfall | 47.830 | 66.830 |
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
| minimum | 42.501 | 43.998 |
| maximum | 43.502 | 44.997 |
| distance | 45.504 | 47.496 |
| cap sum | 46.168 | 47.664 |
| constant product out | 45.000 | 46.000 |
| fee in bps | 45.000 | 46.000 |
| gross up | 48.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 43.000 | 44.000 |
| debit floor | 45.000 | 46.497 |
| interest | 47.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 45.000 | 45.000 |
| round up shares | 48.000 | 48.000 |
| linear vesting | 46.000 | 46.500 |
| split remainder | 44.000 | 46.000 |
| mean | 45.000 | 46.000 |
| weighted mean | 49.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 45.000 | 46.000 |
| health threshold | 46.253 | 48.494 |
| reserve shortfall | 47.830 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, default error codes

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.3 | 44.899 | 44.0 | 48 | 48 | 736 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.051 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.229 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.260 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.244 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.229 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.944 | 98.0 | 103 | 104 | 2,137 |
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
| minimum | 42.501 | 62.000 |
| maximum | 43.502 | 61.000 |
| distance | 45.504 | 61.496 |
| cap sum | 46.168 | 63.832 |
| constant product out | 44.000 | 68.000 |
| fee in bps | 44.000 | 64.000 |
| gross up | 47.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 42.000 | 62.000 |
| debit floor | 44.497 | 66.492 |
| interest | 46.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 43.000 | 66.000 |
| round up shares | 46.000 | 68.000 |
| linear vesting | 45.500 | 62.000 |
| split remainder | 44.000 | 64.000 |
| mean | 44.000 | 65.000 |
| weighted mean | 48.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 44.000 | 68.000 |
| health threshold | 46.253 | 64.494 |
| reserve shortfall | 47.830 | 66.830 |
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
| minimum | 42.501 | 43.998 |
| maximum | 43.502 | 44.997 |
| distance | 45.504 | 47.496 |
| cap sum | 46.168 | 47.664 |
| constant product out | 44.000 | 46.000 |
| fee in bps | 44.000 | 46.000 |
| gross up | 47.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 42.000 | 44.000 |
| debit floor | 44.497 | 46.497 |
| interest | 46.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 43.000 | 45.000 |
| round up shares | 46.000 | 48.000 |
| linear vesting | 45.500 | 46.500 |
| split remainder | 44.000 | 46.000 |
| mean | 44.000 | 46.000 |
| weighted mean | 48.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 44.000 | 46.000 |
| health threshold | 46.253 | 48.494 |
| reserve shortfall | 47.830 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.3 (signed) | 47.492 | 47.0 | 50 | 51 | 615 |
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
| minimum | 44.501 | 62.000 |
| maximum | 45.502 | 61.000 |
| distance | 47.504 | 61.496 |
| cap sum | 48.168 | 63.832 |
| constant product out | 47.000 | 68.000 |
| fee in bps | 47.000 | 64.000 |
| gross up | 50.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 45.000 | 62.000 |
| debit floor | 47.000 | 66.492 |
| interest | 49.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 47.000 | 66.000 |
| round up shares | 50.000 | 68.000 |
| linear vesting | 48.000 | 62.000 |
| split remainder | 46.000 | 64.000 |
| mean | 47.000 | 65.000 |
| weighted mean | 51.000 | 72.000 |
| squared norm | 50.000 | 65.000 |
| moving average | 48.000 | 64.000 |
| utilization | 47.000 | 68.000 |
| health threshold | 48.253 | 64.494 |
| reserve shortfall | 49.830 | 66.830 |
| haircut | 49.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.3 | 136.197 | 95.5 | 317 | 324 | 7,288 |
| Rattle | 621.483 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 136.197 | 621.483 |
| Wallet allowance | 81.935 | 269.362 |
| Receipt claim | 81.000 | 437.000 |
| Input-fee swap | 191.852 | 888.937 |
| Output-fee swap | 190.827 | 891.926 |
| Add liquidity | 136.987 | 811.494 |
| Remove liquidity | 81.000 | 432.000 |
| Pump purchase | 318.546 | 1862.908 |
| Fee schedule | 136.886 | 354.819 |
| Vesting | 69.939 | 124.387 |
| Vault coverage | 73.000 | 142.000 |

## 14 financial and validator calculations

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.3 | 238.478 | 129.0 | 488 | 2334 | 10,216 |
| Lean-SVM | 424.234 | 281.0 | 937 | 4044 | 20,904 |
| Optimized Rust | 742.472 | 270.5 | 2274 | 11518 | 14,824 |
| Optimized C | 751.828 | 267.5 | 2269 | 11644 | 15,792 |
| Quasar | 762.388 | 291.5 | 2290 | 11536 | 16,240 |
| Pinocchio | 778.193 | 305.0 | 2330 | 11600 | 15,392 |
| Rattle | 836.322 | 295.0 | 2285 | 11916 | 18,104 |
| TypeSOL | 848.554 | 351.5 | 2522 | 11440 | 28,136 |
| Handwritten sBPF | 996.218 | 710.0 | 2722 | 13724 | 11,288 |
| Anchor | 1948.309 | 1475.5 | 3484 | 12773 | 87,944 |

Rootbit used fewer mean CU than Rattle in 14 of 14 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 238.478 | 836.322 |
| Wallet allowance | 112.261 | 281.533 |
| Receipt claim | 234.116 | 992.054 |
| Input-fee swap | 416.309 | 1239.014 |
| Output-fee swap | 418.701 | 1243.341 |
| Add liquidity | 471.224 | 2088.259 |
| Remove liquidity | 251.851 | 1101.226 |
| Pump purchase | 465.592 | 1926.350 |
| Fee schedule | 471.424 | 2089.577 |
| Vesting | 67.770 | 143.205 |
| Vault coverage | 68.000 | 142.000 |
| Rent transition | 73.749 | 105.697 |
| Compute budget | 95.343 | 118.825 |
| Leader priority | 120.500 | 138.000 |
| Block admission | 71.858 | 99.432 |

Against handwritten sBPF by mean CU, Rootbit won 14, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 238.478 | 996.218 |
| Wallet allowance | 112.261 | 415.151 |
| Receipt claim | 234.116 | 1175.476 |
| Input-fee swap | 416.309 | 2076.626 |
| Output-fee swap | 418.701 | 2051.416 |
| Add liquidity | 471.224 | 2561.948 |
| Remove liquidity | 251.851 | 1327.394 |
| Pump purchase | 465.592 | 1522.464 |
| Fee schedule | 471.424 | 2141.813 |
| Vesting | 67.770 | 73.268 |
| Vault coverage | 68.000 | 71.000 |
| Rent transition | 73.749 | 107.332 |
| Compute budget | 95.343 | 119.352 |
| Leader priority | 120.500 | 216.000 |
| Block admission | 71.858 | 87.814 |
