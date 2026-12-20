"""Check the optional register allocation build against all finance arms."""
from verify_finance import verify
from rb import helperproof,ir
from rb.language import Program
from rb.compiler import Compiler
from pathlib import Path
import json

blob=ir.encode(Path('compare/full.root').read_text())
c=Compiler(Program(blob))
c.live_alloc=c.compact_errors=True
binary=c.build()[0]
helpers=helperproof.prove(binary,c.labels['ratio'],c.labels['power'])
arms=[]
for op in range(1,15):
    result=verify(binary,op,blob,live_alloc=True)
    if result['status']!='proved' or result['elf_sha256']!=helpers['elf_sha256']:
        raise ValueError('incomplete proof')
    del result['solver_queries']
    arms.append(result)
print(json.dumps(dict(arms=arms,helpers=helpers),indent=2,sort_keys=True))
