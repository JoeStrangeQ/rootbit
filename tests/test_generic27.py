import json
import unittest
from pathlib import Path

from rb import branches, dev, ir
from rb.compiler import Compiler
from rb.language import Program

SOURCE = Path('examples/v27/orders.root').read_text()


class GenericFunctions(unittest.TestCase):
    def test_exhaustive(self):
        program = Program(ir.encode(SOURCE))
        c = Compiler(program)
        binary = c.build()[0]
        for fixture in json.loads(Path('examples/v27/orders.json').read_text()):
            dev.simulate(c, binary, fixture)
        self.assertEqual(branches.validate(program,binary)['status'],'proved')

    def test_width(self):
        c = Compiler(Program(ir.encode(SOURCE.replace('add<u64>', 'add<u8>'))))
        binary = c.build()[0]
        for a,b,ok in [(250,5,True),(200,56,False),(256,0,False),(0,256,False)]:
            fixture = dict(inputs=dict(side=0,size=b),accounts={'book':dict(bid__amount=a,ask__amount=0)},
                           expect={'book.bid__amount':255} if ok else {},status=0 if ok else 13)
            dev.simulate(c,binary,fixture)

    def test_static_failures(self):
        for old,new in [('case Side.Sell','case _'), ('Sell\nstruct','Sell Post\nstruct'),
                        ('case Side.Buy','case Side.Sell'), ('case Side.Buy','case Other.Buy'),
                        ('checked enum','enum'), ('exhaustive side','exhaustive size'),
                        ('add<u64>','add'), ('add<u64>','add<u16>'), ('y:T','y:u8'),
                        ('-> T','-> U'), ('x:T','y:T'), ('amount, size)','amount)')]:
            with self.subTest(old=old,new=new), self.assertRaises(ValueError):
                Compiler(Program(ir.encode(SOURCE.replace(old,new)))).build()
