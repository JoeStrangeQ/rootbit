"""Validate paired payouts before exporting the signed transaction dashboard."""
import csv
import json
import sys
from pathlib import Path
from statistics import mean, median
from extended import read, PORTS, stats

folder=Path(sys.argv[1])
report=read(folder,True)
base=Path(__file__).resolve().parent
labels=dict(swap='Swap',stake='Stake',repay='Loan repayment',fill='Order fill',liquidate='Liquidation')
chart={'All paired operations':{},**{label:{} for label in labels.values()}}
for name in PORTS:
    values={op:[] for op in labels}
    sizes={}
    with (folder/(name+'.csv')).open() as f:
        for row in csv.DictReader(f):
            op=row['action']
            values[op].append(int(row['cu']))
            sizes[op]=int(row['bytes'])
    for title in chart:
        ops=[k for k,v in labels.items() if v==title or (title=='All paired operations' and k!='liquidate')]
        if ops==['liquidate'] and name!='rootbit':continue
        units=[x for op in ops for x in values[op]]
        chart[title][name]=dict(**stats(units),median=median(units),bytes=mean(sizes[k] for k in ops))
(base/'signed32.json').write_text(json.dumps(report,indent=2)+'\n')
(base.parent/'docs/signed32.js').write_text('study.stress='+json.dumps(chart,separators=(',',':'))+';\n')
