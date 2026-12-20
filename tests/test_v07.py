import ast
import csv
import unittest
from pathlib import Path
from rb import ir, opt
from rb.compiler import Compiler
from rb.language import Program
from rb.profile import analyze
from rb.sbpf import Assembler

ROOT=Path(__file__).resolve().parents[1]

def build(src):
    c=Compiler(Program(ir.encode(src)))
    _,listing=c.build()
    return c,listing

class BackendTests(unittest.TestCase):
    def test_bounded_retry(self):
        c,_=build((ROOT/'examples/vault.root').read_text())
        self.assertEqual(list(c.repeat_bounds.values()),[252])
        pc=next(iter(c.repeat_bounds))
        target=c.labels[c.insns[pc][3]]
        self.assertLess(target,pc)
        self.assertGreater(analyze(c)['max_instructions'],252*(pc-target))
        a=Assembler()
        a.mark("start")
        a.jump("start")
        with self.assertRaises(ValueError):a.link()

    def test_liveness_at_join(self):
        src="""program test
input x:u64 y:u64
account s mut owned xval:u64 yval:u64
require x <= 20
require y <= 20
if y == 2
s.xval = x + 1
end
s.yval = x
accept"""
        c,listing=build(src)
        self.assertTrue(c.fixed)
        self.assertIn(f'mov r2, r{c.pinned["x"]}',listing)
        self.assertNotIn("goto error_11",listing)

    def test_invalidation(self):
        src="""program test
input z:u64
account s mut owned value:u64
require s.value <= 5
s.value = z
let v = s.value
s.value = v + 1
accept"""
        _,listing=build(src)
        self.assertIn("goto error_11",listing)

    def test_bit_bounds(self):
        facts={"x":(0,15),"y":(0,9)}
        for symbol in ("&","|","^"):
            node=ast.parse("x"+symbol+"y",mode="eval").body
            lo,hi=opt.bounds(node,facts)
            for x in range(16):
                for y in range(10):
                    self.assertTrue(lo<=opt.CALC[type(node.op)](x,y)<=hi)

    def test_all_release_matrices(self):
        for name,count in [('suite/results',2464),('bench/results',165),('bench/atomic',60),('bench/fallback',20)]:
            with (ROOT/(name+'.csv')).open() as f:
                rows=list(csv.DictReader(f))
                self.assertEqual(len(rows),count)
                if name=='bench/fallback':
                    self.assertEqual({r['bump'] for r in rows},{'248'})
