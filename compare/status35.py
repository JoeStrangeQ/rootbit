"""Check detailed and compact status precedence against independent u64 formulas."""
import json
from pathlib import Path
import sys
import z3 as z
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb import ir, branches
from rb.compiler import Compiler
from rb.language import Program

SOURCE = """program order_check
input x:u64 y:u64
account state mut owned result:u64
fn valid(a)
    require a > 0 else 6000
    return a
end
state.result = {}
accept
"""


def check_order(expr, compact, guard_first):
    p = Program(ir.encode(SOURCE.format(expr)))
    c = Compiler(p)
    c.compact_errors = compact
    binary = c.build()[0]

    def spec(env):
        x,y = env['x'],env['y']
        add_overflow = z.ULT(z.UDiv(x,y)+x,x)
        status = z.If(add_overflow,branches.word(11),branches.word(0))
        checks = [(x==0,6000),(y==0,11)]
        for condition,code in (reversed(checks) if guard_first else checks):
            status = z.If(condition,branches.word(code),status)
        return z.If(status==11,branches.word(1),status) if compact else status
    return branches.prove_status(p,binary,spec)


if __name__=='__main__':
    print(json.dumps([dict(expression=expr, compact=compact, **check_order(expr,compact,first))
                      for expr,first in [('x / y + valid(x)',False),('valid(x) + x / y',True)]
                      for compact in (False,True)],indent=2))
