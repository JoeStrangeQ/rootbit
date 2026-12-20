"""Bind each verification summary to the measured ELF and its previous build."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
reports = {}
for src in sorted((Path(__file__).parent.parent/'suite/src').glob('*/program.root')):
    for impl in ('matched','rootbit'):
        group = src.parent.name
        key = f'{impl}-{group}'
        data = json.loads((root/f'{key}.root.json').read_text())
        proof = data['equivalence']
        digest = hashlib.sha256((root/'bin'/impl/f'{group}.so').read_bytes()).hexdigest()
        if (data['status']!='proved' or proof['after']['elf_sha256']!=digest or
                any(proof[k]['status']!='proved' for k in ('before','after'))):
            raise ValueError(key)
        reports[key] = dict(solver=data['solver'],before=proof['before'],after=proof['after'])
if len(reports)!=16:
    raise ValueError('expected sixteen builds')
print(json.dumps(reports,indent=2,sort_keys=True))
