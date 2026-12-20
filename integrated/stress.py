"""Stratified stress replay using the existing signed, atomic two-CPI harness."""
import csv,os,random,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from randomized import groups,impl

def generate(seed=250005,count=10000):
    rng=random.Random(seed)
    for g in groups+['liquidate']:
        for i,k in enumerate(rng.sample(range(256,2**32),count)):
            n=rng.randint(100,20000)
            x=rng.randint(20000,960000)
            y=rng.randint(100000,990000)
            v=rng.randint(20000,820000)
            if g=='swap' and i%2:x=rng.randint(1000,20000)
            if g=='stake':v=rng.randint(20000,min(y,850000))
            if g=='repay' and i%2:v=n+rng.randint(0,200)
            if g=='fill':
                n=n//10*10
                if i%2:v=n//10+rng.randint(0,10)
            if g=='liquidate':
                y=rng.randint(50000,900000)
                v=rng.randint(y*80//100+1,y)
            yield (g,k,n,x,y,v)

if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    folder=Path('stress')
    folder.mkdir(exist_ok=True)
    cases=folder/'cases.csv'
    with cases.open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['action','seed','amount','x','y','v'])
        w.writerows(generate())
    subprocess.run(['cargo','+stable','build','--release','--offline','--locked','--manifest-path','../defi/harness/Cargo.toml','--example','integrated'],check=True)
    exe=Path(os.environ.get('CARGO_TARGET_DIR','../defi/harness/target')).resolve()/'release/examples/integrated'
    def run(name):
        return subprocess.check_output([exe,name],env=dict(os.environ,ROOTBIT_CASES=str(cases),ROOTBIT_LIQUIDATION='1'),text=True).splitlines()
    with ThreadPoolExecutor(max_workers=5) as pool:parts=list(pool.map(run,impl))
    (folder/'results.csv').write_text('\n'.join([parts[0][0]]+[r for part in parts for r in part[1:]])+'\n')
