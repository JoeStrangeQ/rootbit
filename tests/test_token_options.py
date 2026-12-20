import unittest
from rb.compiler import Compiler
from rb.equiv import compare
from rb.ir import encode
from rb.language import Program
from rb.verify import VerificationError, verify


CLEAN_TOKEN_OK = """\
program clean_token_check
input expected:u64
account authority signer
account vault mut owned verified:u64
account src token
ensures signed(authority) == 1
ensures src.delegate_option == 0
ensures src.close_authority_option == 0
ensures vault.verified == expected
require src.authority == authority.key
require src.delegate_option == 0
require src.close_authority_option == 0
vault.verified = expected
accept
"""

MISSING_DELEGATE_CHECK = """\
program missing_delegate
account authority signer
account vault mut owned verified:u64
account src token
ensures src.delegate_option == 0
require src.authority == authority.key
require src.close_authority_option == 0
vault.verified = 1
accept
"""

MISSING_CLOSE_AUTH_CHECK = """\
program missing_close_auth
account authority signer
account vault mut owned verified:u64
account src token
ensures src.close_authority_option == 0
require src.authority == authority.key
require src.delegate_option == 0
vault.verified = 1
accept
"""


class TokenOptionFieldsTests(unittest.TestCase):
    def test_delegate_and_close_authority_proved_with_equivalence(self):
        blob = encode(CLEAN_TOKEN_OK)
        prog = Program(blob)
        report = verify(prog)
        self.assertEqual(report["status"], "proved")
        compiler = Compiler(prog)
        binary, _ = compiler.build(verify_all=True)
        eq = compare(blob, compiler, binary)
        self.assertEqual(eq["before"]["status"], "proved")
        self.assertEqual(eq["after"]["status"], "proved")

    def test_missing_delegate_check_counterexample(self):
        prog = Program(encode(MISSING_DELEGATE_CHECK))
        with self.assertRaises(VerificationError) as ctx:
            verify(prog)
        self.assertEqual(ctx.exception.result["status"], "counterexample")

    def test_missing_close_authority_check_counterexample(self):
        prog = Program(encode(MISSING_CLOSE_AUTH_CHECK))
        with self.assertRaises(VerificationError) as ctx:
            verify(prog)
        self.assertEqual(ctx.exception.result["status"], "counterexample")


if __name__ == "__main__":
    unittest.main()
