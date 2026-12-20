"""Score a local single-port decisions --full CSV against released Rootbit."""
import csv
import gzip
import sys
from pathlib import Path
from extended import COUNT, PORTS, paired, require
from extended_report import render


def load(stream, reference=False):
    rows = {str(i):{} for i in range(1,15)}
    reader = csv.reader(stream)
    require(next(reader)=='impl,group,operation,case,cu,bytes'.split(','), 'wrong CSV header')
    identities=set()
    for name,group,op,index,cu,size in reader:
        if reference and (name!='rootbit' or group!='full'):
            continue
        require(group=='full' and op in rows and name in PORTS+['rattle'], 'wrong workload')
        identities.add((name,int(size)))
        index=int(index)
        require(0<=index<COUNT and index not in rows[op], 'duplicate or invalid case')
        require(int(cu)>0 and int(size)>0,'invalid CU or ELF size')
        rows[op][index]=int(cu)
    require(len(identities)==1 and all(len(v)==COUNT for v in rows.values()),'mixed or incomplete run')
    return identities.pop(),{op:[v[i] for i in range(COUNT)] for op,v in rows.items()}


if __name__=='__main__':
    from extended_report import NAMES
    with Path(sys.argv[1]).open() as f:
        (name,size),trial=load(f)
    with gzip.open(Path(__file__).with_name('results.csv.gz'),'rt') as f:
        (_,base_size),base=load(f,True)
    from hashlib import sha256
    data=Path(sys.argv[1]).with_name('full.csv')
    digest=sha256(data.read_bytes()).hexdigest()
    expected=next(line.split()[0] for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines()
                  if line.endswith('  full.csv'))
    require(digest==expected,'vectors differ from release')
    NAMES['candidate']=NAMES[name]+' candidate'
    print(f"Candidate ELF {size:,} bytes · Rootbit {base_size:,} bytes\n")
    render(dict(inputs_sha256=digest,operations={
        op:paired(dict(rootbit=base[op],candidate=trial[op])) for op in base},
        aggregate=paired(dict(rootbit=sum(base.values(),[]),candidate=sum(trial.values(),[])))))
