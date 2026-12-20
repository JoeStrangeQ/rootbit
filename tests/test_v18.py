import unittest
from rb import dev, ir
from rb.language import Program
from rb.compiler import Compiler


def build(src, compact=False):
    c = Compiler(Program(ir.encode(src)))
    c.compact_errors = compact
    binary, _ = c.build()
    return c, binary


class Terminal(unittest.TestCase):
    def test_errors_and_tail(self):
        src = """program choice
input x:u64
account s mut owned result:u64
require x > 0
require x < 6 else 99
if x < 3
s.result = x
else
s.result = 1
end
accept"""
        for compact in (False, True):
            c,b = build(src,compact)
            for x,code,v in [(0,1 if compact else 13,0),(1,0,1),(2,0,2),(4,0,1),(6,99,0)]:
                dev.simulate(c,b,dict(inputs=dict(x=x),accounts=dict(s=dict(result=0)),
                                      status=code,expect={"s.result":v}))

    def test_preserve_live_source(self):
        c,b = build("""program choice
input x:u64 y:u64
account s mut owned first:u64 second:u64
require x <= 100
require y <= 100
if x >= y
s.first = x-y
else
s.first = y-x
end
s.second = (x+y)*(x+y)
accept""",True)
        for x,y in [(7,5),(3,9),(10,10)]:
            dev.simulate(c,b,dict(inputs=dict(x=x,y=y),accounts=dict(s=dict(first=0,second=0)),
                                  status=0,expect={"s.first":abs(x-y),"s.second":(x+y)**2}))

    def test_division_boundaries(self):
        m=(1<<64)-1
        def limbs(key,n):
            return {key+'__rb17lo':n&m,key+'__rb17hi':n>>64}
        for op in ('/','%'):
            c,b=build(f"""program ratio
input a:u128 b:u128
account s mut owned x:u128
s.x = a {op} b
accept""")
            self.assertLess(len(b),2048)
            for h in [0,1,2**32-1,2**32,m]:
                a=h<<64 | m
                for d in [0,1,3,2**32-1,2**32,2**32+1,m,1<<64,2**127-1]:
                    result=0 if not d else a//d if op=='/' else a%d
                    dev.simulate(c,b,dict(inputs=limbs('a',a)|limbs('b',d),accounts=dict(s=limbs('x',0)),
                                          status=0 if d else 13,expect=limbs('s.x',result)))
