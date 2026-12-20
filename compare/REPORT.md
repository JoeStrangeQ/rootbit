# Rootbit 1.7 · LiteSVM results

[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)

1,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.

## 32 operations, native layouts

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.7 | 46.327 | 46.0 | 52 | 53 | 786 |
| Handwritten sBPF | 46.739 | 46.0 | 49 | 50 | 603 |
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
| All operations | 46.327 | 64.442 |
| add | 42.000 | 62.000 |
| multiply | 43.000 | 61.000 |
| divide | 44.000 | 63.000 |
| remainder | 44.000 | 64.000 |
| intersection | 42.000 | 62.000 |
| union | 43.000 | 61.000 |
| toggle | 44.000 | 60.000 |
| select bits | 49.000 | 64.000 |
| minimum | 42.515 | 62.000 |
| maximum | 43.512 | 61.000 |
| distance | 48.498 | 61.502 |
| cap sum | 46.160 | 63.840 |
| constant product out | 46.000 | 68.000 |
| fee in bps | 44.000 | 64.000 |
| gross up | 47.000 | 68.000 |
| price impact bps | 48.000 | 68.000 |
| credit | 43.000 | 62.000 |
| debit floor | 46.944 | 66.458 |
| interest | 48.000 | 65.000 |
| masked update | 48.000 | 63.000 |
| pro rata | 43.000 | 66.000 |
| round up shares | 46.000 | 68.000 |
| linear vesting | 45.503 | 62.018 |
| split remainder | 52.000 | 64.000 |
| mean | 45.000 | 65.000 |
| weighted mean | 51.000 | 72.000 |
| squared norm | 52.000 | 65.000 |
| moving average | 47.000 | 64.000 |
| utilization | 47.000 | 68.000 |
| health threshold | 51.239 | 64.522 |
| reserve shortfall | 52.085 | 66.817 |
| haircut | 48.000 | 67.000 |

Against handwritten sBPF by mean CU, Rootbit won 20, tied 4 and lost 8.

| Operation | Rootbit mean CU | Handwritten mean CU |
|---|---:|---:|
| All operations | 46.327 | 46.739 |
| add | 42.000 | 44.000 |
| multiply | 43.000 | 45.000 |
| divide | 44.000 | 46.000 |
| remainder | 44.000 | 46.000 |
| intersection | 42.000 | 44.000 |
| union | 43.000 | 45.000 |
| toggle | 44.000 | 46.000 |
| select bits | 49.000 | 49.000 |
| minimum | 42.515 | 43.970 |
| maximum | 43.512 | 44.976 |
| distance | 48.498 | 47.502 |
| cap sum | 46.160 | 47.680 |
| constant product out | 46.000 | 46.000 |
| fee in bps | 44.000 | 46.000 |
| gross up | 47.000 | 49.000 |
| price impact bps | 48.000 | 48.000 |
| credit | 43.000 | 44.000 |
| debit floor | 46.944 | 46.486 |
| interest | 48.000 | 49.000 |
| masked update | 48.000 | 48.000 |
| pro rata | 43.000 | 45.000 |
| round up shares | 46.000 | 48.000 |
| linear vesting | 45.503 | 46.509 |
| split remainder | 52.000 | 46.000 |
| mean | 45.000 | 46.000 |
| weighted mean | 51.000 | 49.000 |
| squared norm | 52.000 | 50.000 |
| moving average | 47.000 | 48.000 |
| utilization | 47.000 | 46.000 |
| health threshold | 51.239 | 48.522 |
| reserve shortfall | 52.085 | 48.000 |
| haircut | 48.000 | 49.000 |

## 32 operations, signed state and u64 tag

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.7 (signed) | 48.327 | 48.0 | 54 | 55 | 818 |
| Rattle | 64.442 | 64.0 | 68 | 72 | 1,166 |

Rootbit used fewer mean CU than Rattle in 32 of 32 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 48.327 | 64.442 |
| add | 44.000 | 62.000 |
| multiply | 45.000 | 61.000 |
| divide | 46.000 | 63.000 |
| remainder | 46.000 | 64.000 |
| intersection | 44.000 | 62.000 |
| union | 45.000 | 61.000 |
| toggle | 46.000 | 60.000 |
| select bits | 51.000 | 64.000 |
| minimum | 44.515 | 62.000 |
| maximum | 45.512 | 61.000 |
| distance | 50.498 | 61.502 |
| cap sum | 48.160 | 63.840 |
| constant product out | 48.000 | 68.000 |
| fee in bps | 46.000 | 64.000 |
| gross up | 49.000 | 68.000 |
| price impact bps | 50.000 | 68.000 |
| credit | 45.000 | 62.000 |
| debit floor | 48.944 | 66.458 |
| interest | 50.000 | 65.000 |
| masked update | 50.000 | 63.000 |
| pro rata | 45.000 | 66.000 |
| round up shares | 48.000 | 68.000 |
| linear vesting | 47.503 | 62.018 |
| split remainder | 54.000 | 64.000 |
| mean | 47.000 | 65.000 |
| weighted mean | 53.000 | 72.000 |
| squared norm | 54.000 | 65.000 |
| moving average | 49.000 | 64.000 |
| utilization | 49.000 | 68.000 |
| health threshold | 53.239 | 64.522 |
| reserve shortfall | 54.085 | 66.817 |
| haircut | 50.000 | 67.000 |

## 10 bounded decisions, common layout

| Implementation | Mean CU | Median | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.7 | 135.484 | 94.5 | 318 | 323 | 7,464 |
| Rattle | 621.254 | 434.5 | 1862 | 1868 | 18,104 |

Rootbit used fewer mean CU than Rattle in 10 of 10 operations.

| Operation | Rootbit mean CU | Rattle mean CU |
|---|---:|---:|
| All operations | 135.484 | 621.254 |
| Wallet allowance | 81.142 | 269.374 |
| Receipt claim | 80.000 | 437.000 |
| Input-fee swap | 191.910 | 888.967 |
| Output-fee swap | 190.840 | 891.937 |
| Add liquidity | 135.998 | 811.499 |
| Remove liquidity | 80.000 | 432.000 |
| Pump purchase | 317.514 | 1862.882 |
| Fee schedule | 135.694 | 354.267 |
| Vesting | 68.741 | 122.617 |
| Vault coverage | 73.000 | 142.000 |
