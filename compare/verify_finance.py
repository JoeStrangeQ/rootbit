"""Check every dispatch arm against the linked binary, assuming local helper contracts."""
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb import branches, ir
from rb.compiler import Compiler
from rb.language import Program

def verify(binary, op):
    program = Program(ir.encode(Path(__file__).with_name('full.root').read_text()))
    compiler = Compiler(program)
    compiler.compact_errors = True
    if compiler.build()[0] != binary:
        raise ValueError('measured ELF differs from compiler output')
    targets = {compiler.labels[k]:k for k in ('power','ratio')}
    return branches.validate(program,binary,operation=op,targets=targets,intervals=(op==13))

if __name__ == '__main__':
    print(json.dumps(verify(Path(sys.argv[1]).read_bytes(),int(sys.argv[2])),sort_keys=True))
