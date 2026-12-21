# Rootbit v3.5 development replay

The opt-in `--range-opt --compact-errors` build promotes stack slots over connected live ranges, redirects dying temporaries, reuses checked comparisons and normalizes paired ratios with an integer scale. The default and `--fused` profiles remain available.

## Local measurements

Seed 350035 generated 10,000 accepted inputs for each of 14 operations. All 12 implementations ran in LiteSVM. The extra baseline uses the v3.4 fused binary. Compare [all measurements](range35.json) and the [two-lane receipt](rehearsal35.json). The Crust binary matches the digest submitted in [PR 5](https://github.com/SrMessiSOL/rootbit/pull/5). Both sides have agreed on the replay protocol. These local results predate a joint freeze and fresh seed.

| Profile | Mean CU | P95 | Max | ELF bytes |
|---|---:|---:|---:|---:|
| Rootbit range | 139.963 | 359 | 616 | 8,392 |
| Rootbit fused | 147.760 | 391 | 755 | 8,840 |
| Crust | 154.547 | 400 | 819 | 10,184 |

Each operation has equal weight. Rootbit has a lower mean than all eleven other builds for 13 operations. Vault Coverage ties at 50 CU with Crust. The [second replay](holdout35.json) uses the same two frozen ELFs and seed 350037. It measures 139.893 CU for Rootbit and 154.516 CU for Crust, with the same per-operation ordering. Both runs are local. The small margin below 140 CU depends on the workload.

Seed 350036 generated 140,000 distinct rejected boundary mutations using the same operation tags. The oracle classified each input before replay. Only the two Rootbit builds ran this lane, both requiring instruction zero to return Custom(1). The range build averaged 58.247 CU against 59.733 for fused. Early minimum checks reduced the cost of operation 6 rejections from 102.72 CU in the previous candidate to 98.90 CU. This measures the compact ABI, not individual error precedence.

Use the [v3.4 prerequisites](FUSED34.md), Python 3.12, Rust 1.100.1, and Lean-Rattle d9db05979dbe443e50ad96aaa45c0f5a1b36365a. Cache dependencies first. From the repository root run

~~~sh
bash compare/replay35.sh "$DATA" "$RATTLE" "$CRUST_ELF" "$OUT"
python3 compare/status35.py | cmp - compare/status35.json
python3 compare/differential35.py | cmp - compare/differential35.json
python3 compare/proof34.py --range-opt | cmp - compare/range35-proof.json
~~~

The [status proofs](status35.json) check four linked programs against explicit formulas for all u64 x and y under a valid fixed ABI. Division by zero and addition overflow return 11, or 1 in compact mode. The custom guard keeps code 6000. Coverage is checked separately from successful outputs. The [finance proof](range35-proof.json) checks output independence for all selectors and acceptance and all six successful output fields for selectors 1 through 14 under the helper assumptions. No claim extends to arbitrary programs, CPI or malformed account layouts.

## Translation validation

The input is the fixed, valid single-account layout in full.root. Helpers are decoded and verified separately. The additional four selectors run in separate solver processes to keep solver ordering and resource limits local. The parent rejects any selector or ELF digest mismatch. The checker groups symbolic paths by normalized successful output expressions and proves both implications for each group. It uses unsigned upper bounds inferred from path conditions and checked arithmetic only on the IR side of an implication from the IR.

For x = qd + r and 0 ≤ y ≤ d, the rounded ratio is qy + floor((ry + bias)/d), where bias is either 0 or d−1. The tail is at most r. The checker verifies intermediate bounds before using this identity. For scale 10¹⁸ it uses two consecutive floors by 10⁹. The power helper is represented by one common function on its verified domain. Unresolved obligations fail the run. A rejected instruction's exact error code is outside this equivalence claim.

## Joint replay protocol

Run `compare/agreement35.py` on an isolated offline host. Both teams should inspect the source revisions, build commands and Python environment. The commitment covers the two ELFs, runner, harness source, generator, oracle, reader and protocol. Each team should reproduce the hashes. Only then agree on a fresh unsigned 64-bit seed. Keep the original commitment and receipt digests outside the output directory.

~~~bash
args=(--runner "$RUNNER" --rattle "$RATTLE" --rootbit "$ROOTBIT_ELF" --crust "$CRUST_ELF" --plan frozen.json)
python3 compare/agreement35.py freeze "${args[@]}"
# After both parties confirm the printed commitment and choose SEED
python3 compare/agreement35.py run "${args[@]}" --commitment "$COMMITMENT" --seed "$SEED" --out trial
python3 compare/agreement35.py audit "${args[@]}" --commitment "$COMMITMENT" --seed "$SEED" --out trial
~~~

Audit regenerates the inputs and recomputes the receipt from the raw CSVs. Compare its printed digest to the independently retained digest. A receipt is not an identity signature. To verify execution, rerun on a second host with the same artifacts. A mismatch aborts the runner and leaves partial output for inspection. This protocol covers accepted cases only. The archived rehearsal used an already known seed and has no external endorsement.

## Differential checks

The range pass can reload immutable fixed-ABI inputs directly after arithmetic calls. Account fields remain mutable. Add Liquidity now averages 360.1480 CU against 371.3898 for Crust. Vault Coverage remains at 50 CU for both builds.

[Cross-build validation](differential35.json) compares the fused and range binaries for selectors 3, 4, 7 and 8. The checker groups symbolic successful paths by output expressions and proves equality of the guard disjunctions for each group. Arithmetic operands in the remaining guard comparisons are consistently abstracted to fresh words. Both builds share arithmetic summaries, so a shared lowering error could pass this check. Vault Coverage separately checks exact status against sequential debit checks on all seven exits under the valid ABI.


## Arithmetic changes

The unsigned high-limb check also rejects a zero divisor before any division by that operand. Each division digit reuses the numerator register for its remainder. Only the quotient needs the final correction on the low digit. For fixed-point exponentiation, the compiler computes one cross term for each square and adds it twice. The decoder matches the inline instruction sequence before applying the scaled product lemma. This profile uses 16 more ELF bytes than the previous development build (8,376).

To reproduce the second local run, repeat the run and audit commands with seed 350037 in a fresh output directory, keeping the same commitment. The archived seed is public.
