import unittest
from pathlib import Path
from types import SimpleNamespace

from rb import branches, ir, localopt
from rb.language import Program
from rb.compiler import Compiler


class LiveAllocation(unittest.TestCase):
    def test_finance(self):
        p = Program(ir.encode(Path('compare/full.root').read_text()))
        c = Compiler(p)
        c.compact_errors = c.live_alloc = True
        binary, _ = c.build()
        targets = {c.labels[k]: k for k in ('power', 'ratio')}
        for op in (2, 10):
            result = branches.validate(p, binary, operation=op, targets=targets)
            self.assertEqual(result['status'], 'proved')

    def test_live_scratch(self):
        code = [(0x55,2,0,'error_1',1,'guard'),
                (0x79,2,1,88,0,'load size'),
                (0x79,4,1,96,0,'load data'),
                (0x7b,1,2,96,0,'store size')]
        c = SimpleNamespace(insns=code.copy(), labels={}, sections=[], repeat_bounds={})
        localopt.allocate(c)
        self.assertEqual(c.insns,code)

    def test_conflicting_predecessors(self):
        code = [(0x55,3,0,'join',1,'branch'),
                (0xb7,2,0,0,1,'constant'),
                (0xb7,2,0,0,1,'required at join')]
        c = SimpleNamespace(insns=code.copy(), labels={'join':2}, sections=[], repeat_bounds={})
        localopt.allocate(c)
        self.assertEqual(c.insns,code)
