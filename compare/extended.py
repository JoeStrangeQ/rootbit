"""Reject incomplete or unpaired replays before computing any rankings."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from statistics import mean

PORTS = 'rootbit assembly c rust pinocchio quasar anchor typesol lean'.split()
COUNT = 10000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stats(values):
    ordered = sorted(values)
    return dict(mean=round(mean(values), 6), p95=ordered[(95*len(values)-1)//100],
                maximum=ordered[-1])


def paired(rows):
    first = rows['rootbit']
    require(all(len(v) == len(first) for v in rows.values()), 'unpaired rows')
    rivals = [v for k,v in rows.items() if k != 'rootbit']
    result = dict(metrics={k:stats(v) for k,v in rows.items()}, cases=len(first))
    if rivals:
        delta = [ours-min(others) for ours,*others in zip(first,*rivals)]
        result.update(wins=sum(d<0 for d in delta), ties=delta.count(0),
                      losses=sum(d>0 for d in delta), worst_delta=max(delta))
    return result


def read(folder, signed, short=False, holdout=False, *, signed_extras=()):
    require(len(set(signed_extras))==len(signed_extras)
            and set(signed_extras)<=({'crust','sated'} if signed else set()), 'invalid signed port')
    impl = PORTS+list(signed_extras) if signed else PORTS+['rattle']+([] if short or holdout else ['sated'])
    actions = 'swap stake repay fill liquidate'.split() if signed else list(map(str,range(1,15)))
    if holdout:
        actions = ['8']
    inputs = folder/('cases.csv' if signed else 'full.csv')
    keys = {op: {} for op in actions}
    with inputs.open() as f:
        reader = csv.reader(f)
        if signed:
            next(reader)
        for line in reader:
            if signed:
                op,seed,*rest = line
                n,x,y,v = map(int,rest)
                payout = dict(swap=y*n*997//(x*1000+n*997),stake=n*v//x,
                              repay=n*y//v,fill=n//10,liquidate=n*21//20)[op]
                key = int(seed)
                value = (n,payout)
            else:
                key,op = int(line[0]),line[1]
                require(key==len(keys[op]) and len(line)==17 and line[11]=='1','invalid vector')
                value = tuple(map(int,line[2:11]))
            require(key not in keys[op], 'duplicate input ID')
            keys[op][key] = value
    for op,table in keys.items():
        require(len(table)==COUNT, 'incomplete inputs '+op)
        if not signed:
            require(len(set(table.values()))==COUNT,'repeated inputs '+op)
    if holdout:
        with (folder.parent/'full.csv').open() as original:
            prior = {tuple(map(int,r[2:11])) for r in csv.reader(original) if r[1]=='8'}
        require(len(prior)==COUNT and prior.isdisjoint(keys['8'].values()),'holdout overlap')
    rows = {op:{} for op in actions}
    bumps = {}
    for name in impl:
        source = folder/"short" if short and name=="rootbit" else folder
        active = [op for op in actions if name=='rootbit' or op!='liquidate']
        vals = {op:{} for op in active}
        sizes = {}
        for op in active:
            program = op if signed else ('kernels' if name=='rattle' else 'full')
            sizes[op] = (source/'bin'/name/(program+'.so')).stat().st_size
        with (source/(name+'.csv')).open() as f:
            reader = csv.reader(f)
            next(reader)
            for line in reader:
                if signed:
                    who,op,seed,bump,n,payout,cu,size = line
                    key = int(seed)
                    require(keys[op][key]==(int(n),int(payout)), 'wrong payout')
                    require(bumps.setdefault((op,key),bump)==bump, 'different PDA bumps')
                else:
                    who,group,op,seed,cu,size = line
                    require(group=='full','wrong suite')
                    key = int(seed)
                require(who==name and op in active and int(size)==sizes[op] and int(cu)>0,
                        'unexpected measurement '+str(line))
                require(key not in vals[op], 'duplicate measurement')
                vals[op][key] = int(cu)
        for op in active:
            require(vals[op].keys()==keys[op].keys(), 'unpaired data '+name+'/'+op)
            rows[op][name] = [vals[op][key] for key in keys[op]]
    common = {name:[x for op in actions if op!='liquidate' for x in rows[op][name]]
              for name in impl}
    comparison = {}
    if short:
        require((folder/'short/full.csv').read_bytes()==inputs.read_bytes(),'different trial inputs')
        deltas = []
        seen = set()
        with (folder/'rootbit.csv').open() as f:
            reader = csv.reader(f)
            next(reader)
            for name,group,op,key,cu,size in reader:
                require(name=='rootbit' and group=='full','invalid baseline')
                key = int(key)
                require((op,key) not in seen and key in keys[op] and int(cu)>0,'bad baseline ID')
                seen.add((op,key))
                deltas.append(rows[op]['rootbit'][key]-int(cu))
        require(len(deltas)==COUNT*len(actions),'missing baseline')
        comparison = dict(faster=sum(x<0 for x in deltas),slower=sum(x>0 for x in deltas),
                          unchanged=deltas.count(0), largest_saving=-min(deltas))
    exceptions = []
    if not signed:
        for op,table in rows.items():
            for key,cu in enumerate(table['rootbit']):
                best=min((v[key],name) for name,v in table.items() if name!='rootbit')
                if best[0]<=cu:
                    exceptions.append(dict(operation=int(op),case=key,rootbit=cu,rival=best[1],cu=best[0]))
    return dict(changes=comparison,exceptions=exceptions,inputs_sha256=hashlib.sha256(inputs.read_bytes()).hexdigest(),
                aggregate=paired(common), operations={op:paired(v) for op,v in rows.items()})


if __name__ == '__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('signed','finance','short','holdout'):
        raise SystemExit('usage: extended.py signed|finance|short|holdout folder')
    print(json.dumps(read(Path(sys.argv[2]),sys.argv[1]=='signed',sys.argv[1] in ('short','holdout'),sys.argv[1]=='holdout'),indent=2))
