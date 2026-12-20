"""Paired, reproducible LiteSVM workloads. Run from repo root."""
import csv,os,random,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
base=Path(__file__).resolve().parent
groups=['swap','stake','repay','fill']
impl='rootbit assembly c rust pinocchio quasar anchor typesol lean'.split()

def generate(seed,count):
    rng=random.Random(seed)
    cases=[]
    for i,g in enumerate(groups):
        for k in rng.sample(range(256,2**32),count):
            n=rng.randint(10,1900)*10 if i==3 else rng.randint(100,19000)
            x=rng.randint(50000,500000)
            y=rng.randint(100000,800000)
            v=rng.randint(20000,200000)
            cases.append((g,k,n,x,y,v))
    return cases

if __name__=='__main__':
    os.chdir(base)
    seed=int(os.getenv('ROOTBIT_SEED','150031'))
    count=int(os.getenv('ROOTBIT_COUNT','1000'))
    if not 1<=count<=10000:raise ValueError('sample count outside range')
    cases=generate(seed,count)
    out=Path(os.getenv('ROOTBIT_OUT','random'))
    out.mkdir(exist_ok=True)
    with (out/'cases.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['action','seed','amount','x','y','v'])
        w.writerows(cases)
    (out/'seed.json').write_text(str(seed)+'\n')
    subprocess.run(['cargo','+stable','build','--release','--offline','--locked','--manifest-path','../defi/harness/Cargo.toml','--example','integrated'],check=True)
    exe=Path(os.environ.get('CARGO_TARGET_DIR','../defi/harness/target')).resolve()/'release/examples/integrated'
    def run(name):
        data=subprocess.check_output([exe,name],env=dict(os.environ,ROOTBIT_CASES=str(out/'cases.csv')),text=True)
        print(name,len(data.splitlines())-1,flush=True)
        return data.splitlines()
    with ThreadPoolExecutor(max_workers=9) as pool:parts=list(pool.map(run,impl))
    (out/'results.csv').write_text('\n'.join([parts[0][0]]+[r for part in parts for r in part[1:]])+'\n')
