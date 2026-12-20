"""Validate paired payouts before exporting the signed transaction dashboard."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from statistics import mean, median
from extended import read, PORTS, stats, require

folder=Path(sys.argv[1])
optional=('crust','sated')
extras=sys.argv[2:]
report=read(folder,True,signed_extras=extras)
require(report['inputs_sha256']=='2f624de60f579a75473642da1feb187b9cd3f7b7ce5bcd4dcd491152777e7c2c',
        'unexpected signed fixtures for seed 560033')
report['seed']=560033
report['excluded']={name:'No signed settlement ELF set supplied'
                    for name in optional if name not in extras}
report['program_sha256']={}
base=Path(__file__).resolve().parent
labels=dict(swap='Swap',stake='Stake',repay='Loan repayment',fill='Order fill',liquidate='Liquidation')
chart={'All paired operations':{},**{label:{} for label in labels.values()}}
for name in PORTS+extras:
    values={op:[] for op in labels}
    sizes={}
    with (folder/(name+'.csv')).open() as f:
        for row in csv.DictReader(f):
            op=row['action']
            values[op].append(int(row['cu']))
            sizes[op]=int(row['bytes'])
    report['program_sha256'][name]={
        op:hashlib.sha256((folder/'bin'/name/(op+'.so')).read_bytes()).hexdigest()
        for op in sizes}
    for title in chart:
        ops=[k for k,v in labels.items() if v==title or (title=='All paired operations' and k!='liquidate')]
        if ops==['liquidate'] and name!='rootbit':continue
        units=[x for op in ops for x in values[op]]
        chart[title][name]=dict(**stats(units),median=median(units),bytes=mean(sizes[k] for k in ops))
(base/'signed33.json').write_text(json.dumps(report,indent=2)+'\n')
(base.parent/'docs/signed33.js').write_text('study.stress='+json.dumps(chart,separators=(',',':'))+';\n')
