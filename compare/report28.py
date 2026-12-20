"""Pair fixed-seed observations by operation and case before computing any rank."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean,median
import sys

base=Path(__file__).resolve().parent
root=Path(sys.argv[1])
labels=list(json.loads((base.parent/'docs/comparison.js').read_text().split('=',1)[1].strip().rstrip(';'))['full'])
ports='rootbit assembly c rust pinocchio quasar anchor typesol lean rattle sated'.split()
common=[1,2,9,10,11,12,13,14]
allops=list(range(1,15))
rows={i:{} for i in allops}
sizes={}


def read(port,file,ops,slot):
    size=None
    for i in ops:
        rows[i][port]=[0]*10000
    with (root/file).open() as f:
        for r in csv.DictReader(f):
            op,index,cu,n=map(int,(r['operation'],r['case'],r['cu'],r['bytes']))
            if (op not in ops or r['impl']!=slot or r['group']!='full' or not 0<=index<10000
                    or rows[op][port][index] or cu<=0 or n<=0 or size not in (None,n)):
                raise ValueError((file,r))
            size=n
            rows[op][port][index]=cu
    if any(0 in rows[i][port] for i in ops):
        raise ValueError(file)
    sizes[file]=size


for k in ports:
    read(k,k+'.csv',allops,k)
read('previous','control/control.csv',allops,'rootbit')
read('crust','wide/native.csv',[1,2],'rootbit')
read('crust','six/native.csv',common[2:],'rootbit')
for i in allops:
    if i!=2 and rows[i]['previous']!=rows[i]['rootbit']:
        raise ValueError('unrelated CU change')


def summary(ops,participants):
    result={}
    for i in [0]+ops:
        result[labels[i]]=group={}
        for name in participants:
            x=sorted(n for j in ([i] if i else ops) for n in rows[j][name])
            group[name]=dict(mean=mean(x),median=median(x),p95=x[len(x)*95//100-1],maximum=x[-1])
            if ops==allops:
                group[name]['bytes']=sizes[name+'.csv']
    return result


shared=summary(common,ports+['crust'])
full=summary(allops,ports)
lines=['# Rootbit 2.8 · paired comparisons','','[Scope and replay](PAIRED.md) · [Raw CU](paired.csv.gz) · [All 14](paired-finance.json)','',
       '| Operation | 2.7 CU | 2.8 CU | Crust CU | Rootbit wins | Ties | Crust wins |',
       '|---|---:|---:|---:|---:|---:|---:|']
for i in [0]+common:
    selected=[i] if i else common
    x,y,z=([v for j in selected for v in rows[j][k]] for k in ('previous','rootbit','crust'))
    wins=sum(a<b for a,b in zip(y,z))
    ties=sum(a==b for a,b in zip(y,z))
    lines.append(f'| {labels[i]} | {mean(x):.3f} | {mean(y):.3f} | {mean(z):.3f} | {wins:,} | {ties:,} | {len(y)-wins-ties:,} |')
(base/'PAIRED_RESULTS.md').write_text('\n'.join(lines)+'\n')
with gzip.GzipFile(str(base/'paired.csv.gz'),'wb',mtime=0) as f:
    f.write(('operation,case,'+','.join(ports)+',previous,crust\n').encode())
    for i in allops:
        group=rows[i]
        for j in range(10000):
            values=[group[k][j] for k in ports+['previous']]
            values.append(group['crust'][j] if i in common else '')
            f.write((','.join(map(str,[i,j]+values))+'\n').encode())
(base/'paired-finance.json').write_bytes((root/'finance.json').read_bytes())
(base.parent/'docs/paired.js').write_text('Object.assign(study,'+json.dumps(dict(full=full,shared=shared),separators=(',',':'))+');\n')
files=['full.csv','control/bin/rootbit/full.so','bin/rootbit/full.so','wide/bin/rootbit/full.so','six/bin/rootbit/full.so']
(base/'paired.sha256').write_text(''.join(hashlib.sha256((root/k).read_bytes()).hexdigest()+'  '+k+'\n' for k in files))
