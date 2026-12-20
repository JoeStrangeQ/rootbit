"""Check every dispatch arm against the linked binary, assuming local helper contracts."""
import json
import sys
import os
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb import branches, ir
from rb.compiler import Compiler
from rb.language import Program

def verify(binary, op, blob=None):
    if blob is None:
        blob=ir.encode(Path(__file__).with_name('full.root').read_text())
    program = Program(blob)
    compiler = Compiler(program)
    compiler.compact_errors = True
    compiler.short_power = os.environ.get("ROOTBIT_SHORT_POWER")=="1"
    if compiler.build()[0] != binary:
        raise ValueError('measured ELF differs from compiler output')
    targets = {compiler.labels[k]:k for k in ('power','ratio')}
    return branches.validate(Program(blob),binary,operation=op,targets=targets,intervals=(op==13))

if __name__ == '__main__':
    print(json.dumps(verify(Path(sys.argv[1]).read_bytes(),int(sys.argv[2])),sort_keys=True))
