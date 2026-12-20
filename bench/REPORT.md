# Rootbit 1.0 RC integration benchmarks

Nine implementations and two historical baselines ran 51 checks on each of three authorities in LiteSVM 0.18.1. Across all 33 executables, 165 successful transactions and 1,518 rejection cases passed.

## Compute units per transaction

The first table shows the median of the three authorities for each operation. Lower values mean less compute. Each column is independent. A row may combine different authorities.

| Implementation | Increment | Deposit | Withdraw | Fund | Release |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.0 RC | 746 | 1,625 | 1,632 | 1,946 | 1,956 |
| Handwritten sBPF | **741** | **1,623** | **1,624** | **1,944** | **1,946** |
| Optimized C | 774 | 1,782 | 1,781 | 2,105 | 2,105 |
| Quasar | 792 | 1,764 | 1,776 | 2,077 | 2,102 |
| TypeSOL | 1,191 | 2,181 | 2,192 | 2,500 | 2,509 |
| Rootbit 0.6.1 | 3,096 | 2,797 | 2,804 | 4,296 | 4,306 |
| Rootbit 0.5 | 3,107 | 2,835 | 2,847 | 4,331 | 4,346 |
| Anchor | 3,687 | 4,648 | 4,625 | 6,143 | 6,122 |
| Pinocchio | 3,111 | 3,084 | 3,074 | 4,580 | 4,575 |
| Optimized Rust | 3,119 | 2,920 | 2,914 | 4,415 | 4,415 |
| Lean-SVM | 3,128 | 3,038 | 3,047 | 4,538 | 4,550 |

## Complete ELF size in bytes

| Implementation | counter | vault | escrow |
|---|---:|---:|---:|
| Rootbit 1.0 RC | 1,632 | 3,832 | 3,920 |
| Handwritten sBPF | 1,448 | **3,016** | **3,104** |
| Optimized C | 1,480 | 4,376 | 4,456 |
| Quasar | 1,832 | 4,664 | 4,696 |
| TypeSOL | 3,512 | 8,928 | 8,864 |
| Rootbit 0.6.1 | **1,056** | 3,256 | 3,344 |
| Rootbit 0.5 | 1,144 | 3,880 | 3,936 |
| Anchor | 43,544 | 55,920 | 56,072 |
| Pinocchio | 1,312 | 5,064 | 5,152 |
| Optimized Rust | 1,232 | 3,680 | 3,768 |
| Lean-SVM | 1,960 | 4,304 | 4,352 |

## Atomic DeFi transactions

Each transaction starts from a vault balance of 100. Two instructions withdraw 17 and fund escrow. The third releases all 17 to the designated vendor. Each instruction makes a real SPL Token CPI. A separate invalid release verifies rollback of both transfers and both program states. Columns show median transaction CU across three authorities.

| Implementation | Withdraw and fund | Withdraw, fund and release |
|---|---:|---:|
| Rootbit 1.0 RC | 3578 | 5534 |
| Handwritten sBPF | 3568 | 5514 |
| Optimized C | 3886 | 5991 |
| Quasar | 3853 | 5955 |
| TypeSOL | 4692 | 7201 |
| Rootbit 0.6.1 | 7100 | 11406 |
| Anchor | 10768 | 16890 |
| Pinocchio | 7654 | 12229 |
| Optimized Rust | 7329 | 11744 |
| Lean-SVM | 7585 | 12135 |

[Atomic transaction data](atomic.csv) · [Source execution profiles](profiles.json)

## Matched transactions

Authorities require different numbers of PDA attempts. Rootbit, assembly and C compute canonical PDAs with SHA-256 and runtime curve validation in descending bump order. The other implementations use their own PDA paths. The extra [low-bump fixture](fallback.csv) exercises eight search attempts. These are fixed cases, not an estimate of mainnet frequency.

### Authority seed 9

PDA bumps were counter 254, vault 255, escrow 255.

| Implementation | Increment | Deposit | Withdraw | Fund | Release |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.0 RC | 746 | 1,625 | 1,632 | 1,624 | 1,634 |
| Handwritten sBPF | **741** | **1,623** | **1,624** | **1,622** | **1,624** |
| Optimized C | 774 | 1,782 | 1,781 | 1,781 | 1,781 |
| Quasar | 792 | 1,764 | 1,776 | 1,753 | 1,778 |
| TypeSOL | 1,191 | 2,181 | 2,192 | 2,177 | 2,186 |
| Rootbit 0.6.1 | 3,096 | 2,797 | 2,804 | 2,796 | 2,806 |
| Rootbit 0.5 | 3,107 | 2,835 | 2,847 | 2,831 | 2,846 |
| Anchor | 3,687 | 4,648 | 4,625 | 4,643 | 4,622 |
| Pinocchio | 3,111 | 3,084 | 3,074 | 3,080 | 3,075 |
| Optimized Rust | 3,119 | 2,920 | 2,914 | 2,915 | 2,915 |
| Lean-SVM | 3,128 | 3,038 | 3,047 | 3,038 | 3,050 |

### Authority seed 10

PDA bumps were counter 255, vault 255, escrow 254.

| Implementation | Increment | Deposit | Withdraw | Fund | Release |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.0 RC | 424 | 1,625 | 1,632 | 1,946 | 1,956 |
| Handwritten sBPF | **419** | **1,623** | **1,624** | **1,944** | **1,946** |
| Optimized C | 450 | 1,782 | 1,781 | 2,105 | 2,105 |
| Quasar | 468 | 1,764 | 1,776 | 2,077 | 2,102 |
| TypeSOL | 868 | 2,181 | 2,192 | 2,500 | 2,509 |
| Rootbit 0.6.1 | 1,596 | 2,797 | 2,804 | 4,296 | 4,306 |
| Rootbit 0.5 | 1,607 | 2,835 | 2,847 | 4,331 | 4,346 |
| Anchor | 2,187 | 4,648 | 4,625 | 6,143 | 6,122 |
| Pinocchio | 1,611 | 3,084 | 3,074 | 4,580 | 4,575 |
| Optimized Rust | 1,619 | 2,920 | 2,914 | 4,415 | 4,415 |
| Lean-SVM | 1,628 | 3,038 | 3,047 | 4,538 | 4,550 |

### Authority seed 11

PDA bumps were counter 254, vault 255, escrow 253.

| Implementation | Increment | Deposit | Withdraw | Fund | Release |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.0 RC | 746 | 1,625 | 1,632 | 2,268 | 2,278 |
| Handwritten sBPF | **741** | **1,623** | **1,624** | **2,266** | **2,268** |
| Optimized C | 774 | 1,782 | 1,781 | 2,429 | 2,429 |
| Quasar | 792 | 1,764 | 1,776 | 2,400 | 2,425 |
| TypeSOL | 1,191 | 2,181 | 2,192 | 2,823 | 2,832 |
| Rootbit 0.6.1 | 3,096 | 2,797 | 2,804 | 5,796 | 5,806 |
| Rootbit 0.5 | 3,107 | 2,835 | 2,847 | 5,831 | 5,846 |
| Anchor | 3,687 | 4,648 | 4,625 | 7,643 | 7,622 |
| Pinocchio | 3,111 | 3,084 | 3,074 | 6,080 | 6,075 |
| Optimized Rust | 3,119 | 2,920 | 2,914 | 5,915 | 5,915 |
| Lean-SVM | 3,128 | 3,038 | 3,047 | 6,038 | 6,050 |

## Low-bump vault stress case

Seed 16 was selected specifically to exercise the bounded retry loop. These measurements are excluded from the three-authority medians. The compiler uses two inline attempts and continues the same search at bump 253.

| Implementation | Deposit | Withdraw |
|---|---:|---:|
| Rootbit 1.0 RC | 3894 | 3901 |
| Handwritten sBPF | 3892 | 3893 |
| Optimized C | 4050 | 4049 |
| Quasar | 4026 | 4038 |
| TypeSOL | 4442 | 4453 |
| Rootbit 0.6.1 | 13297 | 13304 |
| Anchor | 15148 | 15125 |
| Pinocchio | 13584 | 13574 |
| Optimized Rust | 13420 | 13414 |
| Lean-SVM | 13538 | 13547 |

## Scope

The tests start with existing accounts. Escrow release requires the depositor to sign and sends the full amount to the preselected token account. The Anchor variant uses Anchor account constraints with manual dispatch and the Solana SDK for token calls. The optimized Rust variant uses unsafe raw offsets. None of the implementations is audited.

[Raw measurements](results.csv) · [Methods and build instructions](REPRODUCE.md) · [Shared specification](SPEC.md)
