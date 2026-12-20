"""Validate signed settlement observations and build a separate stress chart."""
import csv
import json
from pathlib import Path
from statistics import mean, median
from fractions import Fraction
from stress import generate, groups, impl

base=Path(__file__).resolve().parent
folder=base/'stress'
labels=dict(swap='Swap',stake='Stake',repay='Loan repayment',fill='Order fill',liquidate='Liquidation')
names=dict(zip(impl,['Rootbit 1.9','Handwritten sBPF','Optimized C','Optimized Rust','Pinocchio','Quasar','Anchor','TypeSOL','Lean-SVM']))
with (folder/'cases.csv').open() as f:
    rows=csv.reader(f)
    next(rows)
    cases=[(g,*map(int,nums)) for g,*nums in rows]
if cases!=list(generate()):raise ValueError('stress inputs differ from seed')
expected={}
for g,k,n,x,y,v in cases:
    payout={'swap': y-Fraction(x*y,x+Fraction(997*n,1000)),
            'stake': Fraction(n*v,x),'repay': Fraction(n*y,v),
            'fill': Fraction(n,10),'liquidate':Fraction(n*21,20)}[g]
    if g=='liquidate' and (v*5<=4*y or 2*n>v):raise ValueError('position')
    for name in (['rootbit'] if g=='liquidate' else impl):
        expected[name,g,k]=(n,int(payout))
bumps={}
sizes={}
measurements={}
with (folder/'results.csv').open() as f:
    for r in csv.DictReader(f):
        name,g,k=r['implementation'],r['action'],int(r['seed'])
        if expected.pop((name,g,k))!=(int(r['amount']),int(r['payout'])):
            raise ValueError('settlement mismatch')
        bump,size,cu=map(int,(r['bump'],r['bytes'],r['cu']))
        if not (0<=bump<=255 and bump==bumps.setdefault((g,k),bump)
                and size>0 and size==sizes.setdefault((name,g),size) and cu>0):
            raise ValueError('invalid measurement')
        measurements.setdefault((name,g),[]).append(cu)
if expected:raise ValueError('incomplete stress results')
data={}
lines=['# Rootbit 1.9 · signed DeFi stress tests','',
       '[Method](../STRESS.md) · [Fixtures](cases.csv) · [Measurements](results.csv)','']
for label,selected in [('All paired operations',groups)]+[(labels[g],[g]) for g in labels]:
    rows=data[label]={}
    for name in (['rootbit'] if selected==['liquidate'] else impl):
        v=sorted(cu for g in selected for cu in measurements[name,g])
        rows[name]=dict(mean=mean(v),median=median(v),p95=v[len(v)*95//100-1],
                        maximum=v[-1],bytes=mean(sizes[name,g] for g in selected))
    lines+=['## '+label,'','| Implementation | Mean CU | Median | P95 | Max | ELF bytes |',
            '|---|---:|---:|---:|---:|---:|']
    for name,r in sorted(rows.items(),key=lambda item:item[1]['mean']):
        lines.append(f'| {names[name]} | {r["mean"]:.3f} | {r["median"]} | {r["p95"]} | {r["maximum"]} | {r["bytes"]} |')
    lines.append('')
(folder/'REPORT.md').write_text('\n'.join(lines))
(base.parent/'docs'/'stress.js').write_text('study.stress='+json.dumps(data,separators=(',',':'))+';\n')
