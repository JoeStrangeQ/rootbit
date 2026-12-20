from pathlib import Path
import unittest

from rb import dev, ir
from rb.compiler import Compiler
from rb.language import Program

SOURCE=Path('examples/v34/quotes.root').read_text()


class RecordFunctions(unittest.TestCase):
    def test_layout_and_calls(self):
        p=Program(ir.encode(SOURCE))
        self.assertEqual(p.input_size,32)
        self.assertEqual(p.inputs['bids__1__fee'],(24,'u64'))
        c=Compiler(p)
        elf=c.build()[0]
        inputs=dict(zip(p.inputs,[30,5,42,3]))
        dev.simulate(c,elf,dict(inputs=inputs,accounts={'out':{'first':0,'second':0}},
                               status=0,expect={'out.first':30,'out.second':39}))

    def test_explicit_default(self):
        explicit=SOURCE.replace('bids[0].amount)','bids[0].amount,0)')
        self.assertEqual(ir.encode(SOURCE),ir.encode(explicit))

    def test_errors(self):
        for before,after,msg in [
            ('bids[0]','bids[2]',r'line 10: unknown record field or index bids\[2\]'),
            ('Quote[2]','Quote[65]',r'line 4: bids record count'),
            ('fee=0','fee=-1',r'line 4: net.fee expects'),
            ('amount, fee=0','amount=0, fee','required parameter after default'),
            ('net(bids[0].amount)','net()',r'wrong function arguments for net, expected 1..2, got 0')]:
            with self.subTest(after=after),self.assertRaisesRegex(ValueError,msg):
                ir.encode(SOURCE.replace(before,after))
