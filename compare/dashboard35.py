"""Build the full-suite table from the pinned raw benchmark outputs."""
import hashlib
import json
from pathlib import Path
from statistics import mean, median
import sys
from report35 import load, flat
from extended import stats, require


def main(folder):
    old=Path('docs/fused34.js').read_text().strip()
    full=json.loads(old[old.index('{'):-2])['full']
    report=json.loads(Path('compare/range35.json').read_text())['accepted']
    require(len(full)==15 and set(full['All operations'])==set(report)-{'baseline'},'coverage')
    for name in full['All operations']:
        entry=report[name]
        path=folder/('crust/native.csv' if name=='crust' else name+'.csv')
        require(hashlib.sha256(path.read_bytes()).hexdigest()==entry['results'],'unexpected run')
        rows=load(path,'rootbit' if name=='crust' else name,entry['bytes'])
        for i,(row,values) in enumerate(zip(full.values(),[flat(rows),*rows])):
            expected=entry['operations'][i-1] if i else entry['mean']
            require(round(mean(values),4 if i else 6)==expected,'mean mismatch')
            row[name]=dict(**stats(values),median=median(values),bytes=entry['bytes'])
    print('study.full='+json.dumps(full,separators=(',',':'))+';')


if __name__=='__main__':
    main(Path(sys.argv[1]))
