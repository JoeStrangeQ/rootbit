"""Join the eleven full implementations and Crust on identical accepted cases."""
import csv
import gzip
import json
from pathlib import Path
from statistics import mean, median

base = Path(__file__).resolve().parent
docs = base.parents[1] / 'docs'
full = json.loads((docs/'comparison.js').read_text().split('=',1)[1].strip().rstrip(';'))['full']
labels = list(full)
ports = list(full['All operations'])
ops = [1,2,9,10,11,12,13,14]
samples = {op:{k:[0]*10000 for k in ports+['crust']} for op in ops}


def insert(op, port, index, cu):
    column = samples[op][port]
    if not 0<=index<10000 or column[index] or cu<=0:
        raise ValueError((op,port,index))
    column[index]=cu


with gzip.open(base.parent/'results.csv.gz','rt') as f:
    for row in csv.DictReader(f):
        if row['group']=='full' and int(row['operation']) in samples:
            insert(int(row['operation']),row['impl'],int(row['case']),int(row['cu']))
with gzip.open(base/'cases.csv.gz','rt') as f:
    for row in csv.DictReader(f):
        op,index = int(row['operation']),int(row['case'])
        insert(op,'crust',index,int(row['crust']))
        for k in ('rootbit','sated'):
            if samples[op][k][index]!=int(row[k]):
                raise ValueError('unpaired case')


def stats(values):
    x=sorted(values)
    if not x[0]:
        raise ValueError('missing observation')
    return dict(mean=mean(x),median=median(x),p95=x[len(x)*95//100-1],maximum=x[-1])


data={}
for op in [0]+ops:
    data[labels[op]]={k:stats(x for i in ([op] if op else ops) for x in samples[i][k])
                      for k in ports+['crust']}

# Optional v2.7 live allocation on the same v2.6 cases. Keep the original
# control data in comparison.js for direct replay of the earlier study.
live={op:{'rootbit':[0]*10000} for op in range(1,15)}
with gzip.open(base.parent/'live.csv.gz','rt') as f:
    for row in csv.DictReader(f):
        if (row['impl'],row['group'],row['bytes'])!=('rootbit','full','10264'):
            raise ValueError('unexpected live binary')
        op,index,cu=map(int,(row['operation'],row['case'],row['cu']))
        column=live[op]['rootbit']
        if not 0<=index<10000 or column[index] or cu<=0:
            raise ValueError('invalid observation')
        column[index]=cu

updates={}
for op in [0]+list(live):
    updates[labels[op]]=dict(stats(x for i in ([op] if op else live)
                                   for x in live[i]['rootbit']),bytes=10264)
for op in [0]+ops:
    data[labels[op]]['rootbit']=stats(x for i in ([op] if op else ops) for x in live[i]['rootbit'])
print(data[labels[0]]['rootbit'],updates[labels[0]])
(docs/'shared.js').write_text('study.shared='+json.dumps(data,separators=(',',':'))+
    ';\nconst liveFinance='+json.dumps(updates,separators=(',',':'))+';\n')
