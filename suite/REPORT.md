# Rootbit 0.9 benchmark results

Lower CU is better. Each mean weights 224 successful calls equally. Wins compare the median of seven inputs per operation. Tied leads are counted separately. See [method and limitations](README.md).

| Implementation | Mean CU | Sole wins | Tied leads | Mean ELF bytes |
|---|---:|---:|---:|---:|
| Handwritten sBPF | 46.73 | 10 | 6 | 603 |
| Rootbit 0.9 | 47.09 | 16 | 6 | 761 |
| Optimized C | 53.01 | 0 | 0 | 729 |
| Optimized Rust | 53.21 | 0 | 0 | 781 |
| Pinocchio | 61.23 | 0 | 0 | 845 |
| Quasar | 67.21 | 0 | 0 | 2163 |
| Lean-SVM | 68.20 | 0 | 0 | 1512 |
| TypeSOL | 97.92 | 0 | 0 | 2137 |
| Anchor | 1029.42 | 0 | 0 | 72822 |

Rootbit moved from v0.6.1 at 67.61 to 47.09 mean CU, a 30.35% reduction. Its median improved on 32 operations, held on 0 and rose on 0.

## Median CU by operation

| Program | Operation | Handwritten sBPF | Rootbit 0.9 | Optimized C | Optimized Rust | Pinocchio | Quasar | Lean-SVM | TypeSOL | Anchor | Rootbit 0.6.1 | Rootbit 0.6 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| arithmetic | add | 44 | 43 | 49 | 49 | 57 | 63 | 64 | 95 | 1027 | 59 | 62 |
| arithmetic | multiply | 45 | 44 | 49 | 50 | 59 | 65 | 66 | 94 | 1028 | 61 | 67 |
| arithmetic | divide | 46 | 45 | 52 | 52 | 60 | 66 | 69 | 95 | 1030 | 63 | 66 |
| arithmetic | remainder | 46 | 44 | 51 | 51 | 59 | 65 | 69 | 96 | 1029 | 62 | 65 |
| flags | intersection | 44 | 43 | 50 | 50 | 58 | 64 | 64 | 96 | 1026 | 59 | 61 |
| flags | union | 45 | 44 | 50 | 52 | 60 | 66 | 66 | 95 | 1027 | 61 | 63 |
| flags | toggle | 46 | 45 | 50 | 53 | 61 | 67 | 67 | 94 | 1029 | 63 | 65 |
| flags | select bits | 49 | 49 | 52 | 52 | 60 | 66 | 70 | 97 | 1028 | 74 | 76 |
| order | minimum | 45 | 43 | 50 | 52 | 59 | 65 | 64 | 97 | 1027 | 62 | 64 |
| order | maximum | 46 | 44 | 50 | 50 | 58 | 64 | 65 | 96 | 1026 | 64 | 66 |
| order | distance | 47 | 50 | 52 | 50 | 58 | 64 | 68 | 96 | 1025 | 70 | 72 |
| order | cap sum | 48 | 46 | 52 | 53 | 61 | 67 | 68 | 98 | 1029 | 67 | 70 |
| pricing | constant product out | 46 | 47 | 56 | 56 | 64 | 70 | 69 | 102 | 1032 | 66 | 74 |
| pricing | fee in bps | 46 | 45 | 53 | 55 | 62 | 68 | 67 | 98 | 1030 | 63 | 70 |
| pricing | gross up | 49 | 48 | 58 | 58 | 66 | 72 | 72 | 102 | 1034 | 69 | 78 |
| pricing | price impact bps | 48 | 48 | 56 | 56 | 64 | 70 | 72 | 101 | 1032 | 69 | 77 |
| ledger | credit | 44 | 44 | 50 | 49 | 57 | 63 | 64 | 94 | 1025 | 62 | 62 |
| ledger | debit floor | 47 | 50 | 56 | 52 | 60 | 67 | 67 | 100 | 1028 | 70 | 70 |
| ledger | interest | 49 | 49 | 55 | 56 | 64 | 70 | 69 | 97 | 1032 | 78 | 78 |
| ledger | masked update | 48 | 48 | 51 | 52 | 60 | 66 | 69 | 98 | 1028 | 71 | 71 |
| allocation | pro rata | 45 | 44 | 55 | 55 | 63 | 69 | 67 | 101 | 1031 | 61 | 68 |
| allocation | round up shares | 48 | 47 | 58 | 57 | 65 | 71 | 71 | 103 | 1034 | 67 | 76 |
| allocation | linear vesting | 45 | 46 | 49 | 51 | 59 | 65 | 66 | 93 | 1028 | 67 | 69 |
| allocation | split remainder | 46 | 52 | 51 | 53 | 61 | 67 | 73 | 97 | 1030 | 70 | 77 |
| statistics | mean | 46 | 46 | 53 | 53 | 61 | 67 | 66 | 99 | 1028 | 65 | 68 |
| statistics | weighted mean | 49 | 52 | 60 | 60 | 69 | 74 | 73 | 104 | 1037 | 83 | 88 |
| statistics | squared norm | 50 | 53 | 55 | 55 | 63 | 69 | 73 | 98 | 1030 | 79 | 93 |
| statistics | moving average | 48 | 47 | 52 | 52 | 60 | 66 | 69 | 97 | 1028 | 74 | 74 |
| risk | utilization | 46 | 48 | 56 | 57 | 65 | 71 | 68 | 102 | 1033 | 68 | 74 |
| risk | health threshold | 49 | 52 | 54 | 52 | 60 | 66 | 69 | 98 | 1028 | 70 | 78 |
| risk | reserve shortfall | 48 | 54 | 57 | 53 | 61 | 67 | 69 | 101 | 1029 | 76 | 78 |
| risk | haircut | 49 | 48 | 55 | 56 | 64 | 70 | 69 | 100 | 1032 | 71 | 77 |
