"""Regressions from JoeStrangeQ's reports in SrMessiSOL/rootbit #7 and #8."""
import unittest
from rb import branches, dev, ir
from rb.compiler import Compiler
from rb.language import Program
from compare.joint import summarize

RANGE="""program fn_range
type Bps = u64 0..10000
input x:Bps y:Bps
account s mut owned out:Bps
fn add_bps(a, b)
    let sum = a + b
    return sum
end
let res:Bps = Bps(add_bps(x, y))
s.out = res
accept
"""
LOOP="""program loop_verify
input bonus:u64
account s mut owned vals:u64[4] total:u64
invariant s.total == old(s.total) + bonus * 4
for i in 0..4
    s.vals[i] = s.vals[i] + bonus
    s.total = s.total + bonus
done
accept
"""


class CommunityReports(unittest.TestCase):
    def test_checked_function(self):
        c=Compiler(Program(ir.encode(RANGE)))
        binary=c.build()[0]
        for x,y,status in [(0,0,0),(9999,1,0),(10000,1,13),(10001,0,13)]:
            dev.simulate(c,binary,dict(inputs=dict(x=x,y=y),accounts={'s':{'out':0}},
                                      status=status,expect={} if status else {'s.out':x+y}))

    def test_loop(self):
        p=Program(ir.encode(LOOP))
        c=Compiler(p)
        binary=c.build()[0]
        self.assertEqual(branches.validate(p,binary)['status'],'proved')

    def test_carry(self):
        import z3 as z
        a,b=z.BitVecs('a b',64)
        solver=z.Solver()
        solver.add(z.UGE(a+b,b)!=z.BVAddNoOverflow(a,b,False))
        self.assertEqual(solver.check(),z.unsat)

    def test_replay(self):
        result=summarize([1,3,4],[2,3,2])
        self.assertEqual([result[k] for k in ('wins','ties','losses')],[1,1,1])
        with self.assertRaises(ValueError):summarize([1,2],[1])

    def test_call_positions(self):
        source="""program calls
fn dbl(a)
    let t = a + a
    return t
end
input x:u64
account s mut owned v:u64
require dbl(x) > 10
if dbl(x) > 20
s.v = dbl(x) + 1
else
s.v = dbl(dbl(x))
end
accept
"""
        c=Compiler(Program(ir.encode(source)))
        binary=c.build()[0]
        for x,expected in [(6,24),(11,23)]:
            dev.simulate(c,binary,dict(inputs=dict(x=x),accounts={'s':{'v':0}},
                                      status=0,expect={'s.v':expected}))
