"""Run two pinned finance ELFs in the same decisions harness, without network access."""
import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from statistics import mean

HERE=Path(__file__).resolve().parent
OP_COUNT=14
N=10_000


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path,size):
    rows={}
    with path.open() as stream:
        for record in csv.DictReader(stream):
            op,case,cu,length=(int(record[k]) for k in ('operation','case','cu','bytes'))
            if (record['impl']!='rootbit' or record['group']!='full' or length!=size
                    or not 1<=op<=OP_COUNT or not 0<=case<N or (op,case) in rows or cu<=0):
                raise ValueError(f'invalid row in {path}: {record}')
            rows[op,case]=cu
    if len(rows)!=OP_COUNT*N:raise ValueError(f'incomplete replay: {path}')
    return rows


def summarize(x,y):
    if not x or len(x)!=len(y):raise ValueError('unpaired results')
    def stats(values):
        v=sorted(values)
        return dict(mean=mean(v),p95=v[(95*len(v)-1)//100],maximum=v[-1])
    wins=sum(a<b for a,b in zip(x,y))
    ties=sum(a==b for a,b in zip(x,y))
    return dict(rootbit=stats(x),crust=stats(y),wins=wins,ties=ties,losses=len(x)-wins-ties)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('rattle','runner','rootbit','crust','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--seed',required=True,type=int)
    args=parser.parse_args()
    if not 0<=args.seed<2**64:parser.error('expected u64 seed')
    pinned={name:h for h,name in (line.split() for line in (HERE/'fused34.sha256').read_text().splitlines())}
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    runner=args.runner.resolve()
    files={'runner':runner,'source':HERE.parent/'suite/harness/src/bin/decisions.rs',
           'generator':HERE/'full.py','protocol':Path(__file__)}
    for name in ('generate','oracle'):files[name]=args.rattle/'vectors'/(name+'.py')
    for name in ('rootbit','crust'):
        suffix='bin/rootbit/full.so'
        target=out/name/suffix
        target.parent.mkdir(parents=True)
        shutil.copyfile(getattr(args,name),target)
        if digest(target)!=pinned[('crust/' if name=='crust' else '')+suffix]:
            raise ValueError('unrecognized '+name+' ELF')
        files[name]=target
    inputs=out/'full.csv'
    with inputs.open('wb') as stream:
        subprocess.run([sys.executable,HERE/'full.py',args.rattle,'--joint',str(args.seed)],stdout=stream,check=True)
    files['inputs']=inputs
    manifest={key:digest(path) for key,path in files.items()}
    plan=dict(seed=args.seed,sha256=manifest,python=sys.version.split()[0])
    (out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    runs={}
    for name in ('rootbit','crust'):
        folder=out/name
        shutil.copyfile(inputs,folder/'full.csv')
        results=folder/'results.csv'
        with results.open('wb') as stream:
            subprocess.run([runner,'--full','rootbit'],cwd=folder,stdout=stream,check=True)
        if digest(folder/'full.csv')!=manifest['inputs']:raise ValueError('input drift')
        runs[name]=read(results,files[name].stat().st_size)
    if any(digest(p)!=manifest[k] for k,p in files.items()):raise ValueError('artifact drift')
    def score(keys):
        return summarize(*[[run[k] for k in keys] for run in runs.values()])
    keys=sorted(runs['rootbit'])
    report=dict(**plan,bytes={k:files[k].stat().st_size for k in runs},
                results_sha256={k:digest(out/k/'results.csv') for k in runs},
                cases=len(keys),mismatches=0,aggregate=score(keys),
                operations={op:score([(op,i) for i in range(N)]) for op in range(1,OP_COUNT+1)})
    (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['aggregate']))


if __name__=='__main__':main()
