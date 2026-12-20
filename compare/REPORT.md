# Rootbit 2.5 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

10,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, compact errors

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.5 | 45.492 | 45.0 | 48 | 49 | 599 |
| Handwritten sBPF | 46.741 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.054 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.230 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.261 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.444 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.245 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.230 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.947 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.464 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 45.492 | 64.444 |
| add | 43.000 | 62.000 |
| multiply | 44.000 | 61.000 |
| divide | 45.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 43.000 | 62.000 |
| union | 44.000 | 61.000 |
| toggle | 45.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.495 | 62.000 |
| maximum | 43.497 | 61.000 |
| distance | 45.500 | 61.500 |
| cap sum | 46.164 | 63.836 |
| constant product out | 45.000 | 68.000 |
| fee in bps | 45.000 | 64.000 |
| gross up | 48.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 43.000 | 62.000 |
| debit floor | 45.000 | 66.520 |
| interest | 47.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 45.000 | 66.000 |
| round up shares | 48.000 | 68.000 |
| linear vesting | 46.001 | 62.004 |
| split remainder | 44.000 | 64.000 |
| mean | 45.000 | 65.000 |
| weighted mean | 49.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 45.000 | 68.000 |
| health threshold | 46.241 | 64.518 |
| reserve shortfall | 47.835 | 66.835 |
| haircut | 47.000 | 67.000 |

Against handwritten sBPF by mean CU, Rootbit won 29, tied 3 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 45.492 | 46.741 |
| add | 43.000 | 44.000 |
| multiply | 44.000 | 45.000 |
| divide | 45.000 | 46.000 |
| remainder | 44.000 | 46.000 |
| intersection | 43.000 | 44.000 |
| union | 44.000 | 45.000 |
| toggle | 45.000 | 46.000 |
| select bits | 48.000 | 49.000 |
| minimum | 42.495 | 44.010 |
| maximum | 43.497 | 45.005 |
| distance | 45.500 | 47.500 |
| cap sum | 46.164 | 47.671 |
| constant product out | 45.000 | 46.000 |
| fee in bps | 45.000 | 46.000 |
| gross up | 48.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 43.000 | 44.000 |
| debit floor | 45.000 | 46.507 |
| interest | 47.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 45.000 | 45.000 |
| round up shares | 48.000 | 48.000 |
| linear vesting | 46.001 | 46.502 |
| split remainder | 44.000 | 46.000 |
| mean | 45.000 | 46.000 |
| weighted mean | 49.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 45.000 | 46.000 |
| health threshold | 46.241 | 48.518 |
| reserve shortfall | 47.835 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, default error codes

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.5 | 44.898 | 44.0 | 48 | 48 | 736 |
| Handwritten sBPF | 46.741 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.054 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.230 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.261 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.444 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.245 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.230 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.947 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.464 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 44.898 | 64.444 |
| add | 42.000 | 62.000 |
| multiply | 43.000 | 61.000 |
| divide | 44.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 42.000 | 62.000 |
| union | 43.000 | 61.000 |
| toggle | 44.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.495 | 62.000 |
| maximum | 43.497 | 61.000 |
| distance | 45.500 | 61.500 |
| cap sum | 46.164 | 63.836 |
| constant product out | 44.000 | 68.000 |
| fee in bps | 44.000 | 64.000 |
| gross up | 47.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 42.000 | 62.000 |
| debit floor | 44.507 | 66.520 |
| interest | 46.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 43.000 | 66.000 |
| round up shares | 46.000 | 68.000 |
| linear vesting | 45.501 | 62.004 |
| split remainder | 44.000 | 64.000 |
| mean | 44.000 | 65.000 |
| weighted mean | 48.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 44.000 | 68.000 |
| health threshold | 46.241 | 64.518 |
| reserve shortfall | 47.835 | 66.835 |
| haircut | 47.000 | 67.000 |

Against handwritten sBPF by mean CU, Rootbit won 32, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 44.898 | 46.741 |
| add | 42.000 | 44.000 |
| multiply | 43.000 | 45.000 |
| divide | 44.000 | 46.000 |
| remainder | 44.000 | 46.000 |
| intersection | 42.000 | 44.000 |
| union | 43.000 | 45.000 |
| toggle | 44.000 | 46.000 |
| select bits | 48.000 | 49.000 |
| minimum | 42.495 | 44.010 |
| maximum | 43.497 | 45.005 |
| distance | 45.500 | 47.500 |
| cap sum | 46.164 | 47.671 |
| constant product out | 44.000 | 46.000 |
| fee in bps | 44.000 | 46.000 |
| gross up | 47.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 42.000 | 44.000 |
| debit floor | 44.507 | 46.507 |
| interest | 46.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 43.000 | 45.000 |
| round up shares | 46.000 | 48.000 |
| linear vesting | 45.501 | 46.502 |
| split remainder | 44.000 | 46.000 |
| mean | 44.000 | 46.000 |
| weighted mean | 48.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 44.000 | 46.000 |
| health threshold | 46.241 | 48.518 |
| reserve shortfall | 47.835 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.5 (signed) | 47.492 | 47.0 | 50 | 51 | 615 |
| Rattle | 64.444 | 64.0 | 68 | 72 | 1,166 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 47.492 | 64.444 |
| add | 45.000 | 62.000 |
| multiply | 46.000 | 61.000 |
| divide | 47.000 | 63.000 |
| remainder | 46.000 | 64.000 |
| intersection | 45.000 | 62.000 |
| union | 46.000 | 61.000 |
| toggle | 47.000 | 60.000 |
| select bits | 50.000 | 64.000 |
| minimum | 44.495 | 62.000 |
| maximum | 45.497 | 61.000 |
| distance | 47.500 | 61.500 |
| cap sum | 48.164 | 63.836 |
| constant product out | 47.000 | 68.000 |
| fee in bps | 47.000 | 64.000 |
| gross up | 50.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 45.000 | 62.000 |
| debit floor | 47.000 | 66.520 |
| interest | 49.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 47.000 | 66.000 |
| round up shares | 50.000 | 68.000 |
| linear vesting | 48.001 | 62.004 |
| split remainder | 46.000 | 64.000 |
| mean | 47.000 | 65.000 |
| weighted mean | 51.000 | 72.000 |
| squared norm | 50.000 | 65.000 |
| moving average | 48.000 | 64.000 |
| utilization | 47.000 | 68.000 |
| health threshold | 48.241 | 64.518 |
| reserve shortfall | 49.835 | 66.835 |
| haircut | 49.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.5 | 136.206 | 95.5 | 319 | 324 | 7,288 |
| Rattle | 621.518 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 136.206 | 621.518 |
| Wallet allowance | 81.942 | 269.350 |
| Receipt claim | 81.000 | 437.000 |
| Input-fee swap | 191.843 | 888.928 |
| Output-fee swap | 190.820 | 891.935 |
| Add liquidity | 136.991 | 811.495 |
| Remove liquidity | 81.000 | 432.000 |
| Pump purchase | 318.546 | 1862.940 |
| Fee schedule | 136.926 | 355.021 |
| Vesting | 69.990 | 124.509 |
| Vault coverage | 73.000 | 142.000 |

## 14 financial and validator calculations

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.5 | 237.245 | 129.0 | 488 | 2367 | 10,248 |
| Lean-SVM | 423.874 | 281.0 | 937 | 4182 | 20,904 |
| Optimized Rust | 741.724 | 270.5 | 2274 | 12056 | 14,824 |
| Optimized C | 751.039 | 267.5 | 2269 | 12180 | 15,792 |
| Sated | 752.063 | 287.0 | 2293 | 12626 | 15,672 |
| Quasar | 761.639 | 291.5 | 2290 | 12074 | 16,240 |
| Pinocchio | 777.437 | 305.0 | 2330 | 12136 | 15,392 |
| Rattle | 835.423 | 295.0 | 2285 | 12387 | 18,104 |
| TypeSOL | 847.862 | 351.5 | 2522 | 12207 | 28,136 |
| Handwritten sBPF | 995.285 | 710.0 | 2722 | 14216 | 11,288 |
| Anchor | 1947.550 | 1475.5 | 3484 | 13311 | 87,944 |

Rootbit used fewer mean CU than Rattle in 14 of 14 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 237.245 | 835.423 |
| Wallet allowance | 112.268 | 281.516 |
| Receipt claim | 233.634 | 989.372 |
| Input-fee swap | 416.418 | 1239.239 |
| Output-fee swap | 418.769 | 1243.114 |
| Add liquidity | 471.798 | 2092.337 |
| Remove liquidity | 251.881 | 1101.572 |
| Pump purchase | 465.692 | 1926.493 |
| Fee schedule | 468.676 | 2074.300 |
| Vesting | 68.007 | 144.132 |
| Vault coverage | 53.000 | 142.000 |
| Rent transition | 73.721 | 105.656 |
| Compute budget | 95.211 | 118.757 |
| Leader priority | 120.500 | 138.000 |
| Block admission | 71.851 | 99.429 |

Against handwritten sBPF by mean CU, Rootbit won 14, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 237.245 | 995.285 |
| Wallet allowance | 112.268 | 415.164 |
| Receipt claim | 233.634 | 1170.381 |
| Input-fee swap | 416.418 | 2077.773 |
| Output-fee swap | 418.769 | 2053.480 |
| Add liquidity | 471.798 | 2565.682 |
| Remove liquidity | 251.881 | 1327.173 |
| Pump purchase | 465.692 | 1522.532 |
| Fee schedule | 468.676 | 2126.959 |
| Vesting | 68.007 | 73.562 |
| Vault coverage | 53.000 | 71.000 |
| Rent transition | 73.721 | 107.284 |
| Compute budget | 95.211 | 119.199 |
| Leader priority | 120.500 | 216.000 |
| Block admission | 71.851 | 87.806 |
