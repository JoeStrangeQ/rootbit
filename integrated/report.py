import csv
from pathlib import Path
from statistics import mean

base=Path(__file__).resolve().parent
names=dict(rootbit='Rootbit 1.5',assembly='Handwritten sBPF',c='Optimized C',rust='Optimized Rust',quasar='Quasar',lean='Lean-SVM',pinocchio='Pinocchio',anchor='Anchor',typesol='TypeSOL')
groups=['swap','stake','repay','fill']
rows={i:{} for i in names}
with (base/'results.csv').open() as f:
    for row in csv.DictReader(f):
        table=rows[row['implementation']]
        key=(row['action'],int(row['seed']))
        if key in table: raise ValueError('duplicate result')
        table[key]=row
keys={(g,s) for g in groups for s in (9,10,11)}
for name,table in rows.items():
    if table.keys()!=keys:raise ValueError('incomplete '+name)
    for k,r in table.items():
        for field in ['bump','amount','payout']:
            if r[field]!=rows['assembly'][k][field]:raise ValueError('inconsistent '+field)
def cu(i,k):return int(rows[i][k]['cu'])
def avg(i,g=None):return mean(cu(i,k) for k in keys if g is None or k[0]==g)
print("""# Integrated settlement in LiteSVM

Each number is transaction CU. Lower is better. Each action averages three input and authority combinations. The overall mean weights all twelve observations equally. Each ELF performs its own validation, arithmetic, PDA handling and two direct SPL transfers. See the [method](README.md) and [raw measurements](results.csv).

| Implementation | Swap | Stake | Repay | Fill | Mean CU | Mean ELF bytes |
|---|---:|---:|---:|---:|---:|---:|""")
for i in sorted(names,key=avg):
    print('|',names[i],'|',*(f'{avg(i,g):,.2f} |' for g in groups+[None]),f'{mean(int(r["bytes"]) for r in rows[i].values()):,.0f} |')
for other in ['assembly','c','typesol','lean']:
    delta=[cu('rootbit',k)-cu(other,k) for k in keys]
    print(f'\nRootbit versus {names[other]} has {sum(v<0 for v in delta)} wins and {delta.count(0)} ties in 12 cases. Mean difference {mean(delta):+.2f} CU ({mean(delta)/avg(other):+.2%}).')
