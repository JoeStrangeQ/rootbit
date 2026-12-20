import json
import unittest
from pathlib import Path

from rb import branches, dev, ir
from rb.compiler import Compiler
from rb.language import Program

ORDERS = Path('examples/v26/orders.root').read_text()


class ProductTests(unittest.TestCase):
    def test_layout_and_match(self):
        p = Program(ir.encode(ORDERS))
        c = Compiler(p)
        blob = c.build()[0]
        for fixture in json.loads(Path('examples/v26/orders.json').read_text()):
            dev.simulate(c, blob, fixture)
        self.assertEqual(branches.validate(p, blob)['status'], 'proved')

    def test_bad_inputs(self):
        for src in (ORDERS.replace('ask:T','bid:T'),
                    ORDERS.replace('amount:u64','other:Position'),
                    ORDERS.replace(':Pair<Position>',':Pair'),
                    ORDERS.replace('case _','case Side.Buy'),
                    ORDERS.replace('case _','case Side.Sell'),
                    ORDERS.replace('case Side.Buy','case _'),
                    ORDERS.replace('book.bid.amount','book.bid.rate')):
            with self.subTest(src=src), self.assertRaises(ValueError):
                Compiler(Program(ir.encode(src))).build()

    def test_bounded_identity(self):
        for d in [1, 10000, (1<<31)-1]:
            branches.prove_bounded(d)
        for d in [0, 1<<31]:
            with self.assertRaises(ValueError):
                branches.prove_bounded(d)

    def test_specialization_control(self):
        p = Program(ir.encode(Path('compare/full.root').read_text()))
        for specialize in (True, False):
            c = Compiler(p)
            c.compact_errors = True
            c.specialize = specialize
            c.build()
            self.assertEqual(any(op==0x97 and imm==10000 for op,_,_,_,imm,_ in c.insns), specialize)
