"""Aggregate one paired, accepted LiteSVM run and separate compact rejection runs."""
import csv
import json
import sys
from pathlib import Path
from statistics import mean
from joint import digest, summarize
from extended import stats, require

N = 10000


def load(path, name, size):
    rows = [[] for _ in range(14)]
    with path.open() as stream:
        for row in csv.DictReader(stream):
            op, case, cu = (int(row[k]) for k in ('operation','case','cu'))
            require(1 <= op <= 14 and case == len(rows[op-1]) and cu > 0, 'invalid row')
            if name:
                require(row['impl']==name and row['group']=='full' and int(row['bytes'])==size,
                        'unexpected implementation or size')
            else:
                require(row['status']=='1', 'unexpected compact error')
            rows[op-1].append(cu)
    require(all(len(r)==N for r in rows), 'incomplete replay')
    return rows


def flat(rows):
    return [n for row in rows for n in row]


def report(folder):
    inputs = {}
    for key, width in [('full.csv',17), ('bad.csv',11)]:
        seen = [set() for _ in range(14)]
        with (folder/key).open() as stream:
            for row in csv.reader(stream):
                case, op, *fields = map(int,row)
                require(len(row)==width and 1<=op<=14 and case==len(seen[op-1]), 'input order')
                seen[op-1].add(tuple(fields[:9]))
        require(all(len(r)==N for r in seen), 'incomplete inputs')
        inputs[key] = digest(folder/key)
    result = dict(inputs=inputs, accepted={}, rejected={}, cases_per_operation=N)
    for name in 'rootbit baseline crust sated rattle rust c assembly quasar anchor lean typesol pinocchio'.split():
        side = name in ('baseline','crust')
        path = folder/name if side else folder
        who = 'rootbit' if side else name
        elf = path/'bin'/who/('kernels.so' if name=='rattle' else 'full.so')
        size = elf.stat().st_size
        csvfile = path/('native.csv' if side else name+'.csv')
        if side:
            require(digest(path/'full.csv')==inputs['full.csv'], 'different inputs')
        rows = load(csvfile,who,size)
        if name=='rootbit':
            ours = rows
        result['accepted'][name] = dict(**stats(flat(rows)), bytes=size, elf=digest(elf),
            results=digest(csvfile), operations=[round(mean(row),4) for row in rows],
            lower_rootbit_means=sum(sum(x)<sum(y) for x,y in zip(ours,rows)))
        if name=='crust':
            result['paired_crust'] = summarize(flat(ours),flat(rows))
    for name, file in [('rootbit','reject.csv'),('baseline','badbase.csv')]:
        rows = load(folder/file,None,None)
        result['rejected'][name] = dict(**stats(flat(rows)),results=digest(folder/file),
            operations=[round(mean(row),4) for row in rows])
    return result


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
