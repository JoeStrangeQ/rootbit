import unittest
from importlib.util import find_spec
from rb import ir
from rb.compiler import Compiler
from rb.language import Program


@unittest.skipUnless(find_spec("z3"), "install the verify extra")
class BitwiseProofs(unittest.TestCase):
    def check_mask(self, expr, expected):
        source = f"""program mask
input x:u64
account cell mut owned value:u64
ensures cell.value == {expected}
require x == 9223372036854775808
cell.value = {expr}
accept
"""
        compiler = Compiler(Program(ir.encode(source)))
        compiler.build(verify_all=True)
        self.assertEqual(compiler.verification["status"], "proved")

    def test_high_bit(self):
        self.check_mask("x | 1", 2**63+1)
        self.check_mask("x & 1", 0)
        self.check_mask("x ^ x", 0)
        self.check_mask("x ^ 1", "(x | 1)")

    def test_counterexample(self):
        with self.assertRaisesRegex(ValueError, "counterexample"):
            self.check_mask("x | 1", 1)
