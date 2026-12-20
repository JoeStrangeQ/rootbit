import unittest
from pathlib import Path
from importlib.util import find_spec
from rb import client, ir
from rb.language import Program
from rb.compiler import Compiler

class Finance(unittest.TestCase):
    def setUp(self):
        self.p=Program(ir.encode(Path('compare/full.root').read_text()))
        c=Compiler(self.p)
        c.compact_errors=True
        self.elf=c.build()[0]

    def test_generated_sdk(self):
        self.assertEqual(client.typed(client.interface(self.p)),Path('sdk/finance.ts').read_text())

    @unittest.skipUnless(find_spec('z3'),'requires z3')
    def test_bad_dispatch_result(self):
        from rb.branches import validate
        p=Program(ir.encode(Path('compare/full.root').read_text().replace('out.s = hottest','out.s = hottest+1')))
        with self.assertRaisesRegex(ValueError,'counterexample'):
            validate(p,self.elf,operation=14,targets={})

    def test_finance_certificate(self):
        import hashlib,json
        arms=json.loads(Path('compare/finance-proof.json').read_text())['arms']
        self.assertEqual([a['operation'] for a in arms],list(range(1,15)))
        self.assertEqual({a['elf_sha256'] for a in arms},{hashlib.sha256(self.elf).hexdigest()})
