"""Check all 14 arms of the optional fast-return build against the original IR."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from compare.verify_finance import verify
from rb import helperproof,ir
from rb.compiler import Compiler
from rb.language import Program

def prove():
    c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
    c.fast_returns=c.compact_errors=True
    binary=c.build()[0]
    helpers=helperproof.prove(binary,c.labels['ratio'],c.labels['power'])
    arms=[]
    for op in range(1,15):
        result=verify(binary,op,fast_returns=True)
        if result['status']!='proved' or result['elf_sha256']!=helpers['elf_sha256']:
            raise ValueError('incomplete proof')
        del result['solver_queries']
        arms.append(result)
    return dict(arms=arms,helpers=helpers)

if __name__=='__main__':
    print(json.dumps(prove(),sort_keys=True,indent=2))
