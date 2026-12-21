"""Guards and outputs must each be checked in the optimized finance binary."""
import hashlib
import json
import unittest
from pathlib import Path

from compare.differential35 import build
from rb import ir, proof35
from rb.language import Program


class FinanceTranslation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path('compare/full.root').read_text()
        cls.program = Program(ir.encode(cls.source))
        cls.binary,cls.targets = build(cls.program,True)

    def test_report_binds_every_selector(self):
        report = json.loads(Path('compare/range35-proof.json').read_text())
        self.assertEqual([x['operation'] for x in report['arms']],list(range(1,15)))
        for arm in report['arms']:
            self.assertEqual(arm['status'],'proved')
            self.assertEqual(arm['elf_sha256'],hashlib.sha256(self.binary).hexdigest())

    def test_changed_ir_is_rejected(self):
        for old,new in [('require f >= 500000','require f >= 500001'),
                        ('out.p = gross','out.p = 0')]:
            with self.subTest(new=new):
                other = Program(ir.encode(self.source.replace(old,new,1)))
                with self.assertRaisesRegex(ValueError,'inconclusive or mismatch'):
                    proof35.validate(other,self.binary,3,self.targets)

    def test_changed_elf_is_rejected(self):
        pattern = bytes.fromhex('a505000020a10700')
        blob = bytearray(self.binary)
        # Locate the immediate in the fee guard, ignoring its relocation.
        offset = next(i for i in range(120,len(blob),8)
                      if blob[i:i+2]==pattern[:2] and blob[i+4:i+8]==pattern[4:])
        blob[offset+4] ^= 1
        with self.assertRaisesRegex(ValueError,'inconclusive or mismatch'):
            proof35.validate(self.program,bytes(blob),4,self.targets)

    def test_release_receipts_and_site_match_verified_binary(self):
        digest = hashlib.sha256(self.binary).hexdigest()
        plan = Path('compare/freeze35.json').read_bytes()
        self.assertEqual(json.loads(plan)['sha256']['rootbit'],digest)
        for name in ['rehearsal35','holdout35']:
            receipt = json.loads(Path('compare',name+'.json').read_bytes())
            self.assertEqual(receipt['commitment'],hashlib.sha256(plan).hexdigest())
        for name in ['range35','range35-proof','status35','holdout35']:
            source = Path('compare',name+'.json')
            self.assertEqual(source.read_bytes(),Path('docs/evidence',source.name).read_bytes())
        report = json.loads(Path('compare/range35.json').read_bytes())
        self.assertEqual(report['accepted']['rootbit']['elf'],digest)
