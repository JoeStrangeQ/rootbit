"""Independent payout oracle and strict paired comparison of harness results."""
import csv,sys,math
from pathlib import Path
from fractions import Fraction
from statistics import mean
from randomized import generate,impl,groups

names=dict(zip(impl,['Rootbit 1.5','Handwritten sBPF','Optimized C','Optimized Rust','Pinocchio','Quasar','Anchor','TypeSOL','Lean-SVM']))

def load(path):
    with path.open() as f:return list(csv.DictReader(f))

def report(base):
    cases=load(base/'cases.csv')
    seed=int((base/'seed.json').read_text())
    count=len(cases)//4
    if not 1<=count<=10000:raise ValueError('invalid sample count')
    expected={}
    for row in cases:
        g=row['action']
        k,n,x,y,v=[int(row[a]) for a in ['seed','amount','x','y','v']]
        # Alternate expression using exact fractions for the swap.
        payout={'swap':y-Fraction(x*y,x+Fraction(997*n,1000)),
                'stake':Fraction(v,x)*n,'repay':Fraction(y,v)*n,'fill':Fraction(n,10)}[g]
        expected[g,k]=(n,x,y,v,math.floor(payout))
    if [(g,k,*vals[:4]) for (g,k),vals in expected.items()]!=generate(seed,count) or len(cases)!=len(expected):
        raise ValueError('fixture mismatch')
    cu={i:{} for i in impl}
    bump={}
    for r in load(base/'results.csv'):
        name=r['implementation']
        key=r['action'],int(r['seed'])
        n,_,_,_,q=expected[key]
        if (int(r['payout']),int(r['amount']))!=(q,n) or key in cu[name]:
            raise ValueError('payout, amount or duplicate mismatch')
        b=int(r['bump'])
        if b!=bump.setdefault(key,b):raise ValueError('bump mismatch')
        cu[name][key]=int(r['cu'])
    if any(t.keys()!=expected.keys() for t in cu.values()):raise ValueError('incomplete results')
    print('# Randomized integrated benchmark\n')
    print(f'Seed {seed}. Each implementation ran {count} inputs per action. Each input included one successful settlement and six rejection checks. Lower CU is better. Each case has equal weight.\n')
    print('| Implementation | Swap | Stake | Repay | Fill | Mean | P95 | Max |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for name in sorted(impl,key=lambda i:mean(cu[i].values())):
        data=cu[name]
        vals=sorted(data.values())
        cols=[mean(v for (g,k),v in data.items() if g==a) for a in groups]
        print('|',names[name],'|',*(f'{v:,.2f} |' for v in [*cols,mean(vals)]),vals[math.ceil(.95*len(vals))-1],'|',max(vals),'|')
    delta=[cu['assembly'][k]-cu['rootbit'][k] for k in expected]
    print(f'\nRootbit won {sum(d>0 for d in delta)} of {len(delta)} paired cases and tied {delta.count(0)}. Mean assembly minus Rootbit was {mean(delta):.2f} CU ({mean(delta)/mean(cu["assembly"].values()):.2%}).')
    print(f'\nObserved bumps ranged from {min(bump.values())} through {max(bump.values())}. P95 uses nearest rank. Each implementation executed the same cases with two direct token CPIs per success.\n')
    print('See [fixtures](cases.csv), [measurements](results.csv) and [method](../README.md). These are preinitialized paths in LiteSVM. Competitor binaries were retained from v1.4. This comparison does not establish a general speed advantage over assembly.')
if __name__=='__main__':report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'random')
