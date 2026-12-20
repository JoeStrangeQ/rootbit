import json
import unittest
from importlib.util import find_spec
from pathlib import Path

from rb import dev, ir
from rb.compiler import Compiler
from rb.language import Program


class Finance21(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
        cls.c.compact_errors = True
        cls.binary = cls.c.build()[0]

    def test_priority_edges(self):
        for tip in (0, (1<<40)-2500, (1<<64)-2500, (1<<64)-1):
            for loaded in (0, 1, 32768, 32769, 1<<26):
                case = json.loads(Path('sdk/rent.json').read_text())[0]
                case['inputs'] = dict(zip('op a b c d e f g h i'.split(),
                    (13,1,0,0,0,64,65536,1400000,loaded,tip)))
                cost = 720+300*64+65535//4+1400000+8*max(1,(loaded+32767)//32768)
                reward = min((tip+2500)%(1<<64),(1<<40)-1)
                case['expect'] = {'out.p':cost,'out.q':reward*1000000//(cost+1)}
                dev.simulate(self.c,self.binary,case)

    @unittest.skipUnless(find_spec('z3'),'requires z3')
    def test_reject_changed_helpers(self):
        from rb.helperproof import prove
        ratio,power = (self.c.labels[k] for k in ('ratio','power'))
        # Change a branch immediate, exponent bit mask and correction decrement.
        for pc in (ratio,power+9,ratio+111):
            with self.subTest(pc=pc):
                changed = bytearray(self.binary)
                changed[120+8*pc+4] ^= 1
                with self.assertRaises(ValueError):
                    prove(bytes(changed),ratio,power)
