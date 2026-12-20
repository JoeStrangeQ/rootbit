from pathlib import Path
import unittest
from rb.compiler import Compiler
from rb.language import Program
from rb.ir import encode
from rb.profile import analyze, enforce_budget

class BudgetTests(unittest.TestCase):
    def test_threshold(self):
        c=Compiler(Program(encode(Path('integrated/swap.root').read_text())))
        c.build()
        total=analyze(c)['max_instructions']+4000
        self.assertEqual(enforce_budget(c,total,4000),total)
        for cap,extra in [(total-1,4000),(total,0),(total,None),(total,-1)]:
            with self.assertRaises(ValueError):
                enforce_budget(c,cap,extra)

    def test_local(self):
        c=Compiler(Program(encode('program test\naccount a signer\naccept\n')))
        c.build()
        self.assertEqual(enforce_budget(c,1000),analyze(c)['max_instructions'])
