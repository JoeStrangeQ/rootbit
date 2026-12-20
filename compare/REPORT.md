# Rootbit 1.6 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

1,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, native layouts

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
| Rootbit 1.6 | 47.082 | 47.0 | 53 | 54 | 761 |
| Optimized C | 53.052 | 52.0 | 58 | 60 | 729 |
| Optimized Rust | 53.226 | 53.0 | 58 | 60 | 781 |
| Pinocchio | 61.258 | 61.0 | 66 | 69 | 845 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |
| Quasar | 67.242 | 67.0 | 72 | 74 | 2,163 |
| Lean-SVM | 68.228 | 69.0 | 73 | 73 | 1,512 |
| TypeSOL | 97.944 | 98.0 | 103 | 104 | 2,137 |
| Anchor | 1029.461 | 1029.0 | 1034 | 1037 | 72,822 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 47.082 | 64.442 |
| add | 43.000 | 62.000 |
| multiply | 44.000 | 61.000 |
| divide | 45.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 43.000 | 62.000 |
| union | 44.000 | 61.000 |
| toggle | 45.000 | 60.000 |
| select bits | 49.000 | 64.000 |
| minimum | 43.515 | 62.000 |
| maximum | 44.512 | 61.000 |
| distance | 49.498 | 61.502 |
| cap sum | 46.320 | 63.840 |
| constant product out | 47.000 | 68.000 |
| fee in bps | 45.000 | 64.000 |
| gross up | 48.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 44.000 | 62.000 |
| debit floor | 47.944 | 66.458 |
| interest | 49.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 44.000 | 66.000 |
| round up shares | 47.000 | 68.000 |
| linear vesting | 46.503 | 62.018 |
| split remainder | 52.000 | 64.000 |
| mean | 46.000 | 65.000 |
| weighted mean | 52.000 | 72.000 |
| squared norm | 53.000 | 65.000 |
| moving average | 47.000 | 64.000 |
| utilization | 48.000 | 68.000 |
| health threshold | 52.239 | 64.522 |
| reserve shortfall | 53.085 | 66.817 |
| haircut | 48.000 | 67.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.6 (signed) | 49.082 | 49.0 | 55 | 56 | 793 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 49.082 | 64.442 |
| add | 45.000 | 62.000 |
| multiply | 46.000 | 61.000 |
| divide | 47.000 | 63.000 |
| remainder | 46.000 | 64.000 |
| intersection | 45.000 | 62.000 |
| union | 46.000 | 61.000 |
| toggle | 47.000 | 60.000 |
| select bits | 51.000 | 64.000 |
| minimum | 45.515 | 62.000 |
| maximum | 46.512 | 61.000 |
| distance | 51.498 | 61.502 |
| cap sum | 48.320 | 63.840 |
| constant product out | 49.000 | 68.000 |
| fee in bps | 47.000 | 64.000 |
| gross up | 50.000 | 68.000 |
| price impact bps | 50.000 | 68.000 |
| credit | 46.000 | 62.000 |
| debit floor | 49.944 | 66.458 |
| interest | 51.000 | 65.000 |
| masked update | 50.000 | 63.000 |
| pro rata | 46.000 | 66.000 |
| round up shares | 49.000 | 68.000 |
| linear vesting | 48.503 | 62.018 |
| split remainder | 54.000 | 64.000 |
| mean | 48.000 | 65.000 |
| weighted mean | 54.000 | 72.000 |
| squared norm | 55.000 | 65.000 |
| moving average | 49.000 | 64.000 |
| utilization | 50.000 | 68.000 |
| health threshold | 54.239 | 64.522 |
| reserve shortfall | 55.085 | 66.817 |
| haircut | 50.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.6 | 136.384 | 95.5 | 319 | 324 | 7,400 |
| Rattle | 621.254 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 136.384 | 621.254 |
| Wallet allowance | 82.142 | 269.374 |
| Receipt claim | 81.000 | 437.000 |
| Input-fee swap | 192.910 | 888.967 |
| Output-fee swap | 191.840 | 891.937 |
| Add liquidity | 136.998 | 811.499 |
| Remove liquidity | 81.000 | 432.000 |
| Pump purchase | 318.514 | 1862.882 |
| Fee schedule | 136.694 | 354.267 |
| Vesting | 69.741 | 122.617 |
| Vault coverage | 73.000 | 142.000 |
