"""Freeze the accepted replay before a seed exists, then run or audit it offline."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from joint import HERE, N, OP_COUNT, digest, read, summarize

LANES = ('rootbit','crust')


def frozen(args):
    paths = dict(runner=args.runner, harness=HERE.parent/'suite/harness/src/bin/decisions.rs',
                 generator=HERE/'full.py', protocol=Path(__file__), reader=HERE/'joint.py',
                 **{key:getattr(args,key) for key in LANES})
    for key in ('oracle','generate'):
        paths[key] = args.rattle/'vectors'/(key+'.py')
    return dict(schema='rootbit-paired-v1', cases_per_operation=N, operations=OP_COUNT,
                scope='accepted only', python=sys.version.split()[0],
                sha256={k:digest(path) for k,path in paths.items()})


def write(path,data):
    with path.open('x') as f:
        json.dump(data,f,indent=2,sort_keys=True)
        f.write('\n')


def confirm(args):
    if digest(args.plan)!=args.commitment or json.loads(args.plan.read_text())!=frozen(args):
        raise ValueError('agreement or executable changed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['freeze','run','audit'])
    for name in (*LANES,'runner','rattle','plan'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--seed',type=int)
    parser.add_argument('--commitment')
    args=parser.parse_args()
    if args.action=='freeze':
        if args.seed is not None or args.out or args.commitment:
            parser.error('freeze before choosing a seed')
        write(args.plan,frozen(args))
        print(digest(args.plan))
        return
    if not args.out or not args.commitment or args.seed is None or not 0<=args.seed<2**64:
        parser.error('supply the agreed --commitment, --seed (u64) and --out')
    confirm(args)
    out=args.out.resolve()
    execute=args.action=='run'
    if execute:
        out.mkdir(parents=True,exist_ok=False)
    inputs=out/'full.csv'
    # Regenerate the corpus on audit, independently of the receipt.
    data=subprocess.check_output([sys.executable,HERE/'full.py',args.rattle,'--joint',str(args.seed)])
    if execute:
        inputs.write_bytes(data)
    if inputs.read_bytes()!=data:
        raise ValueError('seed or input mismatch')
    results={}
    hashes={}
    for name in LANES:
        directory=out/name
        binary=directory/'bin/rootbit/full.so'
        csv=directory/'results.csv'
        if execute:
            binary.parent.mkdir(parents=True)
            shutil.copyfile(getattr(args,name),binary)
            shutil.copyfile(inputs,directory/'full.csv')
            with csv.open('xb') as stream:
                subprocess.run([args.runner.resolve(),'--full','rootbit'],cwd=directory,
                               stdout=stream,check=True)
        if digest(binary)!=digest(getattr(args,name)) or (directory/'full.csv').read_bytes()!=data:
            raise ValueError('lane drift: '+name)
        results[name]=read(csv,binary.stat().st_size)
        hashes[name]=digest(csv)
    confirm(args)
    keys=sorted(results['rootbit'])
    def score(ids):
        return summarize(*[[results[name][k] for k in ids] for name in LANES])
    receipt=dict(commitment=args.commitment,seed=str(args.seed),inputs=digest(inputs),
                 raw=hashes,cases=len(keys),aggregate=score(keys),
                 operations={str(i):score([(i,j) for j in range(N)]) for i in range(1,OP_COUNT+1)})
    target=out/'receipt.json'
    if execute:
        write(target,receipt)
    if receipt!=json.loads(target.read_text()):
        raise ValueError('receipt mismatch')
    print(digest(target))


if __name__=='__main__':
    main()
