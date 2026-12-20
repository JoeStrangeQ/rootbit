import unittest
from pathlib import Path
from importlib.util import find_spec
from rb import ir
from rb.compiler import Compiler
from rb.language import Program

@unittest.skipUnless(find_spec('z3'),'install verify extra')
class EntryProof(unittest.TestCase):
    def test_reject_mutated_entry(self):
        from rb.equiv import validate
        for name,patterns in [('swap',['r1 += 10504','st64 [r10-128], 255','call sol_sha256',
                  'call sol_curve_validate_point','call sol_try_find_program_address','if r2 != 0 goto L3']),
                  ('cpi/fee',['if r2 == 355','st8 [r10-376], 26','st64 [r10-32], 19'])]:
            blob=ir.encode(Path('verified',name+'.root').read_text())
            c=Compiler(Program(blob))
            binary,_=c.build()
            self.assertTrue(validate(blob,c,binary)['includes_entry'])
            for pattern in patterns:
                with self.subTest(pattern=pattern):
                    pc=next(i for i,x in enumerate(c.insns) if pattern in x[-1])
                    raw=bytearray(binary)
                    raw[120+8*pc+(2 if 'goto L' in pattern else 4)]^=1
                    with self.assertRaises(ValueError):validate(blob,c,bytes(raw))

    def test_token_wire(self):
        from rb.equiv import compare
        for file in Path('verified/cpi').glob('*.root'):
            blob=ir.encode(file.read_text())
            c=Compiler(Program(blob))
            binary,_=c.build()
            result=compare(blob,c,binary)
            for build in ('before','after'):
                self.assertTrue(result[build]['includes_entry'])
