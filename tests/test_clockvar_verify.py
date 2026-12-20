import unittest
from rb.ir import encode
from rb.compiler import Compiler
from rb.equiv import compare
from rb.language import Program
from rb.verify import VerificationError, verify


TIMELOCK_OK = """\
program timelock_withdraw
input amount:u64
account authority signer
account vault mut owned balance:u64 unlock_slot:u64
account time clockvar
ensures signed(authority) == 1
ensures time.slot >= vault.unlock_slot
ensures vault.balance + amount == old(vault.balance)
require amount > 0
require time.slot >= vault.unlock_slot
require vault.balance >= amount
prove safe(vault.balance - amount) == 1
vault.balance = vault.balance - amount
accept
"""

TIMELOCK_MISSING_GUARD = """\
program timelock_bad
input amount:u64
account authority signer
account vault mut owned balance:u64 unlock_slot:u64
account time clockvar
ensures time.slot >= vault.unlock_slot
require amount > 0
require vault.balance >= amount
vault.balance = vault.balance - amount
accept
"""

TIMESTAMP_OK = """\
program timestamp_gate
input deadline:u64
account state mut owned count:u64
account time clockvar
ensures time.unix_timestamp <= deadline
ensures state.count == old(state.count) + 1
require time.unix_timestamp <= deadline
require state.count < 18446744073709551615
state.count = state.count + 1
accept
"""


class ClockvarVerifyTests(unittest.TestCase):
    def test_clockvar_slot_proved_with_equivalence(self):
        blob = encode(TIMELOCK_OK)
        prog = Program(blob)
        report = verify(prog)
        self.assertEqual(report["status"], "proved")
        compiler = Compiler(prog)
        binary, _ = compiler.build(verify_all=True)
        eq = compare(blob, compiler, binary)
        self.assertEqual(eq["before"]["status"], "proved")
        self.assertEqual(eq["after"]["status"], "proved")

    def test_clockvar_missing_guard_counterexample(self):
        prog = Program(encode(TIMELOCK_MISSING_GUARD))
        with self.assertRaises(VerificationError) as ctx:
            verify(prog)
        self.assertEqual(ctx.exception.result["status"], "counterexample")

    def test_clockvar_unix_timestamp_proved_with_equivalence(self):
        blob = encode(TIMESTAMP_OK)
        prog = Program(blob)
        report = verify(prog)
        self.assertEqual(report["status"], "proved")
        compiler = Compiler(prog)
        binary, _ = compiler.build(verify_all=True)
        eq = compare(blob, compiler, binary)
        self.assertEqual(eq["before"]["status"], "proved")
        self.assertEqual(eq["after"]["status"], "proved")


if __name__ == "__main__":
    unittest.main()
