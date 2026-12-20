"""Validate all raw transaction receipts before emitting the community comparison."""
import csv, gzip, hashlib, json, sys
from pathlib import Path
from statistics import mean,median

HERE=Path(__file__).resolve().parent
LABELS=['Wallet allowance','Receipt claim','Input-fee swap','Output-fee swap','Add liquidity',
        'Remove liquidity','Pump purchase','Fee schedule','Vesting','Vault coverage','Rent transition',
        'Compute budget','Leader priority','Block admission']
SIX=list(range(9,15))
WIDE=[1,2]
COMMON=WIDE+SIX
ALL=list(range(1,15))

def read(folder,name,ops,slot):
    result={n:[] for n in ops}
    size=(folder/'bin'/slot/'full.so').stat().st_size
    with (folder/name).open() as f:
        rows=csv.reader(f)
        if next(rows)!=['impl','group','operation','case','cu','bytes']:
            raise ValueError('wrong receipt header')
        for who,group,operation,case,cu,length in rows:
            values=result[int(operation)]
            if (who!=slot or group!='full' or int(case)!=len(values) or
                int(length)!=size or int(cu)<=0):
                raise ValueError(f'unpaired result in {folder}/{name}')
            values.append(int(cu))
    if any(len(v)!=10000 for v in result.values()):
        raise ValueError('incomplete sample')
    return result

def stats(values):
    x=sorted(values)
    return dict(mean=mean(x),median=median(x),p95=x[len(x)*95//100-1],maximum=x[-1])

def main(folder):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split()
        if hashlib.sha256((folder/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('receipt mismatch '+name)
    rows={key:read(folder/'base',file,ALL,key) for key,file in
          [('rootbit','native.csv'),('sated','sated.csv')]}
    rows['fast']=read(folder/'fast','trial.csv',ALL,'c')
    for key,file,slot in [('crust','native.csv','rootbit'),('split','trial.csv','c')]:
        rows[key]=read(folder/'wide',file,WIDE,slot)|read(folder/'six',file,SIX,slot)
    table={}
    summary=[]
    for op in [0]+COMMON:
        label=LABELS[op-1] if op else 'All operations'
        values={k:sum((data[n] for n in ([op] if op else COMMON)),[]) for k,data in rows.items()}
        table[label]={k:stats(v) for k,v in values.items()}
        wins=sum(c<r for c,r in zip(values['crust'],values['rootbit']))
        summary.append('| '+label+' | '+' | '.join(f'{table[label][k]["mean"]:.3f}' for k in rows)+f' | {wins:,} |')
    delta=[a-b for n in ALL for a,b in zip(rows['rootbit'][n],rows['fast'][n])]
    if min(delta)<0:raise ValueError('fast return regression')
    print('Fast savings',sum(x>0 for x in delta),'unchanged',delta.count(0),'mean',mean(delta))
    (HERE/'RESULTS.md').write_text('# Shared operations · mean CU\n\n[Scope and replay instructions](README.md)\n\n'
        '| Operation | Rootbit 2.5 | Sated | Rootbit fast | Crust | Rootbit split | Crust wins vs 2.5 |\n'
        '|---|---:|---:|---:|---:|---:|---:|\n'+'\n'.join(summary)+'\n')
    (HERE.parents[1]/'docs/community.js').write_text('const community='+json.dumps(table,separators=(',',':'))+';\n')
    with gzip.GzipFile(filename=str(HERE/'cases.csv.gz'),mode='wb',mtime=0) as out:
        out.write(('operation,case,'+','.join(rows)+'\n').encode())
        for op in COMMON:
            for i in range(10000):
                out.write((f'{op},{i},'+','.join(str(v[op][i]) for v in rows.values())+'\n').encode())

if __name__=='__main__':main(Path(sys.argv[1]))
