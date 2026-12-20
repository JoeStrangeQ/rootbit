"""Publish only complete checks tied to one binary."""
import json
import sys
from pathlib import Path

import hashlib,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb import ir,helperproof,refinement
from rb.compiler import Compiler
from rb.language import Program
blob=ir.encode(Path("compare/full.root").read_text())
c=Compiler(Program(blob))
c.compact_errors=True
c.short_power=os.environ.get("ROOTBIT_SHORT_POWER")=="1"
binary=Path(os.environ["ELF"]).read_bytes()
if c.build()[0]!=binary: raise ValueError("wrong ELF")
digest=hashlib.sha256(binary).hexdigest()
helpers=helperproof.prove(binary,c.labels["ratio"],c.labels["power"])
bridges=refinement.arithmetic()
if helpers["elf_sha256"]!=digest or len(bridges)!=68: raise ValueError("incomplete contracts")
reports = []
for op in range(1,15):
    item = json.loads((Path(sys.argv[1])/f'{op}.json').read_text())
    if item['operation'] != op or item['status'] != 'proved':
        raise ValueError(op)
    # The fast abstraction may time out differently on other hosts.
    del item['solver_queries']
    reports.append(item)
if {r['elf_sha256'] for r in reports} != {digest}:
    raise ValueError('mixed binaries')
print(json.dumps(dict(
    scope='Acceptance and successful state for the fixed account ABI. 128-bit local arithmetic contracts under the local-call ABI and cut-point mapping.',
    ir_sha256=hashlib.sha256(blob).hexdigest(),elf_sha256=digest,
    helper_edges=helpers['edges'],arithmetic=list(bridges),
    arms=reports),indent=2,sort_keys=True))
