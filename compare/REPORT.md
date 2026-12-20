# Rootbit 2.1 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

1,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, compact errors

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.1 | 45.492 | 45.0 | 48 | 49 | 599 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.052 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.226 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.258 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.242 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.228 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.944 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.461 | 1029.0 | 1034 | 1037 | 72,798 |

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
| minimum | 42.515 | 62.000 |
| maximum | 43.512 | 61.000 |
| distance | 45.498 | 61.502 |
| cap sum | 46.160 | 63.840 |
| constant product out | 45.000 | 68.000 |
| fee in bps | 45.000 | 64.000 |
| gross up | 48.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 43.000 | 62.000 |
| debit floor | 45.000 | 66.458 |
| interest | 47.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 45.000 | 66.000 |
| round up shares | 48.000 | 68.000 |
| linear vesting | 46.006 | 62.018 |
| split remainder | 44.000 | 64.000 |
| mean | 45.000 | 65.000 |
| weighted mean | 49.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 45.000 | 68.000 |
| health threshold | 46.239 | 64.522 |
| reserve shortfall | 47.817 | 66.817 |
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
| minimum | 42.515 | 43.970 |
| maximum | 43.512 | 44.976 |
| distance | 45.498 | 47.502 |
| cap sum | 46.160 | 47.680 |
| constant product out | 45.000 | 46.000 |
| fee in bps | 45.000 | 46.000 |
| gross up | 48.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 43.000 | 44.000 |
| debit floor | 45.000 | 46.486 |
| interest | 47.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 45.000 | 45.000 |
| round up shares | 48.000 | 48.000 |
| linear vesting | 46.006 | 46.509 |
| split remainder | 44.000 | 46.000 |
| mean | 45.000 | 46.000 |
| weighted mean | 49.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 45.000 | 46.000 |
| health threshold | 46.239 | 48.522 |
| reserve shortfall | 47.817 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, default error codes

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.1 | 44.898 | 44.0 | 48 | 48 | 736 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Optimized C | 53.052 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.226 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.258 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.242 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.228 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.944 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.461 | 1029.0 | 1034 | 1037 | 72,798 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 44.898 | 64.442 |
| add | 42.000 | 62.000 |
| multiply | 43.000 | 61.000 |
| divide | 44.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 42.000 | 62.000 |
| union | 43.000 | 61.000 |
| toggle | 44.000 | 60.000 |
| select bits | 48.000 | 64.000 |
| minimum | 42.515 | 62.000 |
| maximum | 43.512 | 61.000 |
| distance | 45.498 | 61.502 |
| cap sum | 46.160 | 63.840 |
| constant product out | 44.000 | 68.000 |
| fee in bps | 44.000 | 64.000 |
| gross up | 47.000 | 68.000 |
| price impact bps | 46.000 | 68.000 |
| credit | 42.000 | 62.000 |
| debit floor | 44.486 | 66.458 |
| interest | 46.000 | 65.000 |
| masked update | 46.000 | 63.000 |
| pro rata | 43.000 | 66.000 |
| round up shares | 46.000 | 68.000 |
| linear vesting | 45.503 | 62.018 |
| split remainder | 44.000 | 64.000 |
| mean | 44.000 | 65.000 |
| weighted mean | 48.000 | 72.000 |
| squared norm | 48.000 | 65.000 |
| moving average | 46.000 | 64.000 |
| utilization | 44.000 | 68.000 |
| health threshold | 46.239 | 64.522 |
| reserve shortfall | 47.817 | 66.817 |
| haircut | 47.000 | 67.000 |

Against handwritten sBPF by mean CU, Rootbit won 32, tied 0 and lost 0.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 44.898 | 46.739 |
| add | 42.000 | 44.000 |
| multiply | 43.000 | 45.000 |
| divide | 44.000 | 46.000 |
| remainder | 44.000 | 46.000 |
| intersection | 42.000 | 44.000 |
| union | 43.000 | 45.000 |
| toggle | 44.000 | 46.000 |
| select bits | 48.000 | 49.000 |
| minimum | 42.515 | 43.970 |
| maximum | 43.512 | 44.976 |
| distance | 45.498 | 47.502 |
| cap sum | 46.160 | 47.680 |
| constant product out | 44.000 | 46.000 |
| fee in bps | 44.000 | 46.000 |
| gross up | 47.000 | 49.000 |
| price impact bps | 46.000 | 48.000 |
| credit | 42.000 | 44.000 |
| debit floor | 44.486 | 46.486 |
| interest | 46.000 | 49.000 |
| masked update | 46.000 | 48.000 |
| pro rata | 43.000 | 45.000 |
| round up shares | 46.000 | 48.000 |
| linear vesting | 45.503 | 46.509 |
| split remainder | 44.000 | 46.000 |
| mean | 44.000 | 46.000 |
| weighted mean | 48.000 | 49.000 |
| squared norm | 48.000 | 50.000 |
| moving average | 46.000 | 48.000 |
| utilization | 44.000 | 46.000 |
| health threshold | 46.239 | 48.522 |
| reserve shortfall | 47.817 | 48.000 |
| haircut | 47.000 | 49.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.1 (signed) | 47.492 | 47.0 | 50 | 51 | 615 |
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
| minimum | 44.515 | 62.000 |
| maximum | 45.512 | 61.000 |
| distance | 47.498 | 61.502 |
| cap sum | 48.160 | 63.840 |
| constant product out | 47.000 | 68.000 |
| fee in bps | 47.000 | 64.000 |
| gross up | 50.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 45.000 | 62.000 |
| debit floor | 47.000 | 66.458 |
| interest | 49.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 47.000 | 66.000 |
| round up shares | 50.000 | 68.000 |
| linear vesting | 48.006 | 62.018 |
| split remainder | 46.000 | 64.000 |
| mean | 47.000 | 65.000 |
| weighted mean | 51.000 | 72.000 |
| squared norm | 50.000 | 65.000 |
| moving average | 48.000 | 64.000 |
| utilization | 47.000 | 68.000 |
| health threshold | 48.239 | 64.522 |
| reserve shortfall | 49.817 | 66.817 |
| haircut | 49.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.1 | 136.115 | 95.5 | 319 | 324 | 7,288 |
| Rattle | 621.254 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 136.115 | 621.254 |
| Wallet allowance | 81.970 | 269.374 |
| Receipt claim | 81.000 | 437.000 |
| Input-fee swap | 191.910 | 888.967 |
| Output-fee swap | 190.840 | 891.937 |
| Add liquidity | 136.998 | 811.499 |
| Remove liquidity | 81.000 | 432.000 |
| Pump purchase | 318.514 | 1862.882 |
| Fee schedule | 136.694 | 354.267 |
| Vesting | 69.220 | 122.617 |
| Vault coverage | 73.000 | 142.000 |

## 14 financial and validator calculations

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 2.1 | 262.382 | 154.5 | 530 | 2462 | 12,416 |
| Lean-SVM | 421.892 | 281.0 | 937 | 3955 | 20,904 |
| Optimized Rust | 736.079 | 274.5 | 2273 | 11552 | 14,824 |
| Optimized C | 745.293 | 271.5 | 2268 | 11678 | 15,792 |
| Quasar | 755.997 | 295.5 | 2289 | 11570 | 16,240 |
| Pinocchio | 771.803 | 306.5 | 2329 | 11634 | 15,392 |
| Rattle | 828.627 | 295.0 | 2284 | 11782 | 18,104 |
| TypeSOL | 842.598 | 354.5 | 2521 | 11254 | 28,136 |
| Handwritten sBPF | 987.969 | 708.0 | 2723 | 13105 | 11,288 |
| Anchor | 1941.905 | 1479.5 | 3483 | 12807 | 87,944 |

Rootbit used fewer mean CU than Rattle in 14 of 14 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 262.382 | 828.627 |
| Wallet allowance | 130.457 | 281.538 |
| Receipt claim | 259.851 | 995.811 |
| Input-fee swap | 443.733 | 1238.338 |
| Output-fee swap | 443.371 | 1243.390 |
| Add liquidity | 516.672 | 2093.011 |
| Remove liquidity | 276.019 | 1099.990 |
| Pump purchase | 517.665 | 1925.962 |
| Fee schedule | 523.275 | 1976.188 |
| Vesting | 76.758 | 142.594 |
| Vault coverage | 76.000 | 142.000 |
| Rent transition | 81.725 | 105.684 |
| Compute budget | 110.975 | 118.840 |
| Leader priority | 134.000 | 138.000 |
| Block admission | 82.842 | 99.431 |

Against handwritten sBPF by mean CU, Rootbit won 12, tied 0 and lost 2.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 262.382 | 987.969 |
| Wallet allowance | 130.457 | 415.056 |
| Receipt claim | 259.851 | 1181.663 |
| Input-fee swap | 443.733 | 2058.632 |
| Output-fee swap | 443.371 | 2072.225 |
| Add liquidity | 516.672 | 2581.373 |
| Remove liquidity | 276.019 | 1327.163 |
| Pump purchase | 517.665 | 1521.559 |
| Fee schedule | 523.275 | 1999.577 |
| Vesting | 76.758 | 73.052 |
| Vault coverage | 76.000 | 71.000 |
| Rent transition | 81.725 | 107.245 |
| Compute budget | 110.975 | 119.222 |
| Leader priority | 134.000 | 216.000 |
| Block admission | 82.842 | 87.794 |
