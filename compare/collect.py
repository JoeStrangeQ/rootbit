"""Publish only complete checks tied to one binary."""
import json
import sys
from pathlib import Path

reports = []
for op in range(1,15):
    item = json.loads((Path(sys.argv[1])/f'{op}.json').read_text())
    if item['operation'] != op or item['status'] != 'proved':
        raise ValueError(op)
    # The fast abstraction may time out differently on other hosts.
    del item['solver_queries']
    reports.append(item)
if len({r['elf_sha256'] for r in reports}) != 1:
    raise ValueError('mixed binaries')
print(json.dumps(dict(
    scope='Acceptance and successful state per opcode for a valid fixed account ABI. Local ratio and power calls assumed deterministic with their specified ABI. No proof of their machine bodies.',
    arms=reports),indent=2,sort_keys=True))
