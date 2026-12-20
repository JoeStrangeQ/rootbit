"""Validate the complete paired matrix before producing rankings."""
from collections import defaultdict
from statistics import mean,median
from pathlib import Path
import csv,hashlib
from workloads import GROUPS

names=dict(rootbit='Rootbit 0.9',assembly='Handwritten sBPF',rust='Optimized Rust',c='Optimized C',pinocchio='Pinocchio',quasar='Quasar',typesol='TypeSOL',anchor='Anchor',lean='Lean-SVM')
ops=[(g,o) for g,rows in GROUPS.items() for o,_ in rows]
matrix=defaultdict(dict)
bins={}
for r in csv.DictReader(open("results.csv")):
    i,g,o,k=r['impl'],r['group'],r['operation'],int(r['case'])
    p=Path('bin')/i/(g+'.so')
    assert i in [*names,'previous','v061'] and (g,o) in ops and k in range(7)
    assert k not in matrix[i,g,o] and p.stat().st_size==int(r['bytes'])
    matrix[i,g,o][k]=int(r['cu'])
    bins[p]=hashlib.sha256(p.read_bytes()).hexdigest()
assert len(matrix)==352 and all(len(v)==7 for v in matrix.values())
Path('SHA256SUMS').write_text(''.join(f'{h}  {p}\n' for p,h in sorted(bins.items())))
def avg(i):return mean(v for g,o in ops for v in matrix[i,g,o].values())
order=sorted(names,key=avg)
med={(i,g,o):median(matrix[i,g,o].values()) for i in [*order,'v061','previous'] for g,o in ops}
def winners(g,o):
    low=min(med[i,g,o] for i in order)
    return [i for i in order if med[i,g,o]==low]
wins=[winners(*pair) for pair in ops]
print('# Rootbit 0.9 benchmark results\n')
print('Lower CU is better. Each mean weights 224 successful calls equally. Wins compare the median of seven inputs per operation. Tied leads are counted separately. See [method and limitations](README.md).\n')
print('| Implementation | Mean CU | Sole wins | Tied leads | Mean ELF bytes |\n|---|---:|---:|---:|---:|')
for i in order:
    size=mean((Path('bin')/i/(g+'.so')).stat().st_size for g in GROUPS)
    print(f'| {names[i]} | {avg(i):.2f} | {wins.count([i])} | {sum(i in w and len(w)>1 for w in wins)} | {size:.0f} |')
delta=[med['v061',g,o]-med['rootbit',g,o] for g,o in ops]
print(f"\nRootbit moved from v0.6.1 at {avg('v061'):.2f} to {avg('rootbit'):.2f} mean CU, a {1-avg('rootbit')/avg('v061'):.2%} reduction. Its median improved on {sum(d>0 for d in delta)} operations, held on {delta.count(0)} and rose on {sum(d<0 for d in delta)}.\n")
print('## Median CU by operation\n')
print('| Program | Operation | '+' | '.join(names[i] for i in order)+' | Rootbit 0.6.1 | Rootbit 0.6 |')
print('|---|---|'+'---:|'*11)
for g,o in ops:
    print(f'| {g} | {o} | '+' | '.join(str(med[i,g,o]) for i in [*order,'v061','previous'])+' |')
