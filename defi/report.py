"""Validate paired measurements and render group and action statistics."""
from pathlib import Path
import csv, statistics as stats, hashlib
names={'rootbit':'Rootbit 0.9','assembly':'Handwritten sBPF','c':'Optimized C','rust':'Optimized Rust','pinocchio':'Pinocchio','quasar':'Quasar','lean':'Lean-SVM','typesol':'TypeSOL','anchor':'Anchor'}
vectors=[tuple(row[:3]) for row in csv.reader(open('vectors.csv'))]
assert len(vectors)==len(set(vectors))==45
data={}
for row in csv.DictReader(open('results.csv')):
    i=row['impl']
    key=(i,row['group'],row['action'],row['scale'])
    assert i in names and key not in data
    path=Path('bin')/i/(row['group']+'.so')
    if path.exists():assert path.stat().st_size==int(row['bytes'])
    data[key]=tuple(int(row[k]) for k in ('program_cu','settled_cu'))
    assert data[key][1]>data[key][0]>0
assert set(data)=={(i,*v) for i in names for v in vectors}
groups=list(dict.fromkeys(v[0] for v in vectors))
def mean(i,g=None,k=0):
    return stats.mean(data[(i,*v)][k] for v in vectors if not g or v[0]==g)
ranking=sorted(names,key=mean)
print('''# Rootbit 0.9 DeFi measurements

Each entry is mean transaction CU in LiteSVM 0.18.1. Lower is better. Each implementation ran 15 actions at three scales. The overall mean gives equal weight to each action. The first four columns measure the signed program instruction alone. Settlement adds one or two classic SPL Token transfers to the same transaction. See [workload definitions and limitations](README.md).

| Implementation | AMM | Staking | Lending | Order book | Program mean | Settled mean |
|---|---:|---:|---:|---:|---:|---:|''')
for i in ranking:
    print('| '+names[i]+' | '+' | '.join(f'{n:,.2f}' for n in [*(mean(i,g) for g in groups),mean(i),mean(i,k=1)])+' |')
for k,label in enumerate(['Program alone','With settlement']):
    print('\n## '+label+' by action\n')
    print('| Action | '+' | '.join(names[i] for i in ranking)+' |')
    print('|---|'+'---:|'*len(ranking))
    for g,a in dict.fromkeys(v[:2] for v in vectors):
        print('| '+g+' / '+a+' | '+' | '.join(f'{stats.mean(data[i,g,a,s][k] for s in "123"):.2f}' for i in ranking)+' |')
print('''
## Validation

The harness compared 405 committed transactions against expected state and token balances. It also required rejection of 405 invalid operations and 108 unsigned calls, and checked atomic rollback after 108 intentionally failed transfers. Each successful action was also simulated without settlement for isolated CU. No rejection CU contributes to the rankings.

[Raw measurements](results.csv) · [Input vectors](vectors.csv) · [Differential checks](differential.csv)''')
