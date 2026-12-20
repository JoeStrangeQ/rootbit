import unittest
from pathlib import Path
from rb import branches, dev, ir, schedule
from rb.language import Program
from rb.compiler import Compiler

FEES=Path('examples/v25/fees.root').read_text()


class RangeTypes(unittest.TestCase):
    def test_limits(self):
        meta={}
        compiler=Compiler(Program(ir.encode(FEES,meta)))
        binary=compiler.build()[0]
        self.assertEqual(meta['ranges']['Bps'],dict(base='u64',min='0',max='10000'))
        self.assertEqual(meta['rangeFields'],{'config.fee':'Bps'})
        for initial,amount,status in [(0,0,0),(1,10000,0),(1,10001,13),(10001,0,13)]:
            dev.simulate(compiler,binary,dict(accounts={'config':dict(fee=initial)},
                inputs=dict(requested=amount),status=status,
                expect={} if status else {'config.fee':amount}))

    def test_bad_conversion(self):
        for old,new in [('Bps(requested)','requested'),('Bps(requested)','10001'),
                        ('0..10000','25..1'),('u64 0..10000','u8 0..256'),
                        ('config.fee = rate','config.fee = requested')]:
            with self.assertRaises(ValueError):
                ir.encode(FEES.replace(old,new))

    def test_equivalence(self):
        for path in ['v24/portfolio','v25/fees']:
            blob=ir.encode(Path('examples/'+path+'.root').read_text())
            c=Compiler(Program(blob))
            c.compact_errors=True
            self.assertEqual(branches.validate(Program(blob),c.build()[0])['status'],'proved')

    def test_dispatch(self):
        src="""program choose
input selector:u64 x:u64
account out mut owned n:u64
require selector >= 1
require selector <= 5
out.n = 0
if selector == 1
out.n = x
else
if selector == 2
out.n = 2
else
if selector <= 3
out.n = 3
else
if selector == 4
out.n = x-1
else
out.n = 5
end
end
end
end
accept"""
        blob=ir.encode(src)
        p=Program(blob)
        self.assertEqual(schedule.peel_dispatch(p)[0][1][0],'if')
        c=Compiler(p)
        c.compact_errors=True
        self.assertEqual(branches.validate(Program(blob),c.build()[0])['status'],'proved')
        for modified in [src.replace('x-1','out.n+1'),src.replace('<= 3','<= 4'),
                         src.replace('<= 5','<= 3'),src.replace('accept','out.n = 1\naccept')]:
            p=Program(ir.encode(modified))
            self.assertIs(schedule.peel_dispatch(p),p.body)
