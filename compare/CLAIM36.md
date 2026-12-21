# Receipt Claim · independent specification draft 1

This proposal covers selector 2 of the finance comparison. It is open for review
by both teams. The unit of comparison is the observable transition, independent
of how either compiler computes a quotient.

## Domain

Fix one program-owned writable 48-byte account and an 80-byte instruction,
ten unsigned little-endian 64-bit words (2,a,b,c,d,e,f,g,h,i). Let M = 2^64 − 1.
Account contents and e through i are arbitrary. Malformed ABI, fees, other
accounts, precise error codes and compute consumption are outside this claim.

## Relation

Accept exactly when b > 0, a ≤ b and c ≤ b. On rejection the transaction
fails with no committed change to the account. On acceptance overwrite all
six words in order with (1,p,q,0,0,0), where p and q are natural numbers
satisfying

    b p ≤ a d < b (p + 1)
    b q ≤ a (b − c) < b (q + 1)

All arithmetic here is over mathematical integers. In particular wrapping
either product at 64 bits before division is invalid. Round each quotient
down independently. For (2,3,1,5) the result is (1,3,1,0,0,0).

## Existence, uniqueness and bounds

Under the guard both numerators are nonnegative and at most M² < 2^128.
Euclidean division by positive b gives exactly one quotient and remainder
for each numerator, with remainder in [0,b). This is equivalent to the two
inequalities above. Since a ≤ b, a d ≤ b d, hence p ≤ d ≤ M.
Since 0 ≤ b − c ≤ b, a (b − c) ≤ a b, hence q ≤ a ≤ M.
Thus no additional output overflow rejection is permitted. For a=b the
outputs are d and b−c. For a=0 both are zero. For c=b only q must vanish.

## Pilot

Run `python3.12 compare/claim36.py EMPTY_DIRECTORY` with an existing empty
directory. The oracle uses integer arithmetic and imports neither compiler.
The Cartesian product of 11 boundary values includes both sides of 2^42
and a full-width product. Files are headerless decimal CSV in harness order.
Each row starts with a lane-local index and all ten instruction words.
Only full.csv appends the six expected output words.

Place a single finance ELF at bin/rootbit/full.so under that directory and
run the release decisions harness there with `--full rootbit`. Repeat in
a separate directory for each build. For Rootbit compact errors only, run
`rejections bin/rootbit/full.so bad.csv`. This checks custom error 1.
An implementation-neutral rejection lane still needs agreement.

Local LiteSVM checks found all 5,555 accepted outputs matched on both the
v3.6 prototype and the Crust ELF pinned in freeze35.json. All 9,086 invalid
vectors were rejected by Rootbit. The harness uses one initial account
pattern and fixed padding. Independent proof obligations remain for arbitrary
prior contents, unused inputs, rollback and equivalence of each linked ELF.
This pilot is separate from the joint random replay.
