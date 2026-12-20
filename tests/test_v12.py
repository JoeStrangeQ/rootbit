import unittest
from unittest.mock import patch
from importlib.util import find_spec
from pathlib import Path
from rb.compiler import Compiler
from rb.language import Program
from rb import ir

BRANCH = """program branch
input n:u64
account state mut owned value:u64
ensures state.value >= old(state.value)
if n == 0
    state.value = state.value + 1
else
    state.value = state.value + n
end
accept
"""

@unittest.skipUnless(find_spec("z3"), "install the verify extra")
class Contracts(unittest.TestCase):
    def compile(self, text):
        compiler = Compiler(Program(ir.encode(text)))
        binary, _ = compiler.build(verify_all=True)
        return binary, compiler.verification

    def test_branches(self):
        _, report = self.compile(BRANCH)
        self.assertEqual(len(report["accepting_paths"]), 2)
        with self.assertRaisesRegex(ValueError, 'counterexample'):
            self.compile(BRANCH.replace('+ n', '- n'))

    def test_underflow(self):
        with self.assertRaisesRegex(ValueError, 'counterexample'):
            self.compile('program proof\ninput n:u64\nprove safe(n - 1) == 1\naccept\n')

    def test_vacuity(self):
        with self.assertRaisesRegex(ValueError, 'no accepting paths'):
            self.compile(BRANCH.replace('if n', 'require n > 1\nrequire n < 1\nif n'))

    def test_timeout(self):
        import z3
        with patch('rb.verify.z.Solver') as solver:
            solver.return_value.check.return_value = z3.unknown
            solver.return_value.reason_unknown.return_value = 'timeout'
            with self.assertRaisesRegex(ValueError, 'inconclusive'):
                self.compile(BRANCH)

    def test_transfer(self):
        text = Path("verified/transfer.root").read_text()
        self.assertEqual(self.compile(text)[1]['status'], 'proved')
        with self.assertRaisesRegex(ValueError, 'counterexample'):
            self.compile(text.replace('balance + amount\naccept', 'balance + amount + 1\naccept'))

    def test_identical_elf(self):
        for name in ('swap','stake','repay','fill'):
            plain = Path('integrated', name+'.root').read_text()
            verified = Path('verified', name+'.root').read_text()
            self.assertEqual(self.compile(verified)[0], Compiler(Program(ir.encode(plain))).build()[0])
