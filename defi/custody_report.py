import csv,statistics,sys
routed=sys.argv[1:]==["--routed"]
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
rows=defaultdict(dict)
for r in csv.DictReader((base/('routed.csv' if routed else 'custody.csv')).open()):
    k=r['group'],r['action'],r['scale']
    dest=rows[r['impl']]
    assert k not in dest
    dest[k]=int(r['settled_cu'])
names=dict(rootbit='Rootbit 1.0 RC',assembly='Handwritten sBPF',c='Optimized C',rust='Optimized Rust',pinocchio='Pinocchio',lean='Lean-SVM',quasar='Quasar',typesol='TypeSOL',anchor='Anchor')
assert rows.keys()==names.keys()
keys=rows['rootbit'].keys()
assert len(keys)==45 and all(d.keys()==keys for d in rows.values())
if routed:
    print("""# Internal settlement through a common adapter

LiteSVM 0.18.1. One instruction invokes a shared C adapter. The adapter calls the selected market program and derives both token movements from its state changes. Each nonzero movement calls that implementation's vault and then SPL Token at depth three. The client supplies market parameters only. Withdrawals use PDA signatures. Each row uses the same adapter binary and deterministic payer. The byte column in the raw CSV counts the market and one distinct vault ELF, excluding the common adapter.

The adapter reads AMM reserve changes, staking and lending principal and reserve changes, or aggregate ask quantity changes and the prior best price. Book fills are bounded to a billion units and price ticks. The harness checks every resulting ledger, SPL balance, nested transfer count, invalid action and a failed settlement per sequence. The initial market is signed by an operator. These preconfigured benchmark fixtures allow direct component calls outside the adapter and do not enforce a production access policy.

Rebuild the shared adapter with bash defi/router-build.sh using the toolchain in suite/clang.sh. Replay using ROOTBIT_ROUTED=1 bash defi/custody.sh > defi/routed.csv and python3 defi/custody_report.py --routed. Other implementations reuse the 0.9 binaries. Each mean weights the 45 vectors equally. Lower CU is better.
""")
else:
    print("""# Composed PDA custody benchmark

LiteSVM 0.18.1, 15 actions at three scales. Each transaction executes the selected implementation's signed market instruction and one vault instruction per nonzero token flow. Two instances of its vault ELF hold separate mint balances. Deposits use the user signature and withdrawals use PDA signatures. The harness checks nested SPL calls, market data, vault ledgers, wallet balances and failed transaction rollback.

The client supplies flows from vectors.csv. The market does not enforce the vault legs. This measures transaction composition, not a trustless exchange. Programs use preinitialized fixtures. PDA search costs depend on seeds. The same deterministic payer and program IDs are used across implementations. Comparison binaries are reused from 0.9. Means weight each vector equally. Lower is better.

Run bash defi/custody.sh > defi/custody.csv from the replay tree and python3 defi/custody_report.py to regenerate this table. The source archive requires rebuilding external ELFs first.

""")
print("""| Implementation | AMM | Staking | Lending | Book | Mean CU |
|---|---:|---:|---:|---:|---:|""")
mean=statistics.mean
for i,d in sorted(rows.items(),key=lambda pair:mean(pair[1].values())):
    print('|',names[i],'|',*(f'{mean(v for k,v in d.items() if not g or k[0]==g):,.2f} |' for g in ['amm','staking','lending','book','']))
if routed:
    print("These totals include all adapter and CPI costs. For the separate client-composed path see [custody](CUSTODY.md).")
for other in ['assembly','c']:
    a,b=rows['rootbit'],rows[other]
    print(f'\nAgainst {names[other]}, Rootbit wins {sum(a[k]<b[k] for k in keys)} and ties {sum(a[k]==b[k] for k in keys)} of 45 transactions.')
