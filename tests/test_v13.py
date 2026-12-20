import struct
import unittest
from pathlib import Path
from importlib.util import find_spec
from rb import ir
from rb.compiler import Compiler
from rb.language import Program


@unittest.skipUnless(find_spec('z3'), 'install verify extra')
class Translation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blob=ir.encode(Path('verified/swap.root').read_text())
        cls.c=Compiler(Program(cls.blob))
        cls.elf,_=cls.c.build()

    def test_settlement(self):
        from rb.equiv import compare
        for name in ('swap','repay','fill','stake','transfer'):
            with self.subTest(name=name):
                blob=ir.encode(Path('verified',name+'.root').read_text())
                c=Compiler(Program(blob))
                elf,_=c.build()
                proof=compare(blob,c,elf)
                for stage in ('before','after'):
                    self.assertEqual(proof[stage]['status'],'proved')

    def mutate(self,pattern,field,value):
        from rb.equiv import validate
        pc=next(i for i,x in enumerate(self.c.insns) if pattern in x[-1])
        raw=bytearray(self.elf)
        struct.pack_into('<i' if field==4 else '<h',raw,120+8*pc+field,value)
        with self.assertRaisesRegex(ValueError,'counterexample'):
            validate(self.blob,self.c,bytes(raw))

    def test_fee_mutation(self):
        self.mutate(' *= 3',4,4)

    def test_threshold_mutation(self):
        self.mutate(' > 1000000',4,999999)

    def test_account_mutation(self):
        self.mutate('ld64 r2, [r7+96]',2,104)

    def test_transfer_mutation(self):
        self.mutate('st8 [r10-440], 3',4,4)

    def test_cpi_contracts(self):
        for file in Path('verified/cpi').glob('*.root'):
            with self.subTest(file=file):
                text=file.read_text()
                c=Compiler(Program(ir.encode(text)))
                c.build()
                self.assertEqual('proved',c.verification['status'])
                with self.assertRaisesRegex(ValueError,'counterexample'):
                    Compiler(Program(ir.encode(text.replace('ensures ','ensures 0 == 1\nensures ',1)))).build()

    def test_implicit_fee_rejected(self):
        text=Path('verified/cpi/fee.root').read_text()
        text=text.replace('transfer_fee_checked','transfer_checked').replace('decimals,fee)','decimals)')
        with self.assertRaisesRegex(ValueError,'explicit fee'):
            Compiler(Program(ir.encode(text))).build()

    def test_loader_mutation(self):
        from rb.equiv import validate
        blob=ir.encode(Path('verified/transfer.root').read_text())
        c=Compiler(Program(blob))
        binary,_=c.build()
        self.assertTrue(validate(blob,c,binary)['includes_entry'])
        pc=next(i for i,x in enumerate(c.insns) if 'if r2 != 1 goto error_3' in x[-1])
        raw=bytearray(binary)
        struct.pack_into('<i',raw,120+8*pc+4,0)
        with self.assertRaisesRegex(ValueError,'counterexample'):
            validate(blob,c,bytes(raw))

    def test_wrong_credit(self):
        text=Path('verified/cpi/fee.root').read_text().replace(' + amount - fee',' + amount')
        with self.assertRaisesRegex(ValueError,'counterexample'):
            Compiler(Program(ir.encode(text))).build()
