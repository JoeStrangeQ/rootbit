from importlib.util import find_spec
import hashlib
import json
import unittest
from pathlib import Path
from rb import ir
from rb.compiler import Compiler
from rb.language import Program
from rb.fixture import pack


class Finance22(unittest.TestCase):
    def setUp(self):
        self.blob = ir.encode(Path('compare/full.root').read_text())

    def test_linked_checks(self):
        c = Compiler(Program(self.blob))
        c.compact_errors = True
        binary = c.build()[0]
        report = json.loads(Path('compare/finance-proof.json').read_text())
        self.assertEqual(report['ir_sha256'], hashlib.sha256(self.blob).hexdigest())
        self.assertEqual(report['elf_sha256'], hashlib.sha256(binary).hexdigest())
        self.assertEqual(len(set(report['arithmetic'])), 68)
        self.assertEqual([arm['operation'] for arm in report['arms']], list(range(1,15)))
        self.assertTrue(all(arm['elf_sha256']==report['elf_sha256'] for arm in report['arms']))

    def test_browser_fixture(self):
        case = json.loads(Path('sdk/rent.json').read_text())[0]
        case['inputs']['i'] = (1<<64)-1
        data, accounts = pack(Program(self.blob), case)
        self.assertEqual(data[-8:], bytes([255])*8)
        self.assertEqual(accounts, bytes([2,48,0])+bytes(48))

    @unittest.skipUnless(find_spec('z3'), 'requires z3')
    def test_wide_contracts(self):
        import z3
        from rb.branches import summary, word
        from rb.ratio import SCALE
        limit = (1 << 64) - 1
        for name, args, expected in [
            ('muldiv', (limit, limit, limit), limit),
            ('muldiv', (limit, limit, limit-1), None),
            ('muldiv', (1, 1, 0), None),
            ('muldiv_up', (limit, limit, limit), limit),
            ('muldiv_up', (3, 7, 4), 6),
            ('muldiv_strict', (0, 2, 1), None),
            ('muldiv_strict', (8, 2, 4), 3),
            ('pow_scaled', (SCALE//2, 3), SCALE//8),
            ('pow_scaled', (SCALE, 65535), SCALE),
            ('pow_scaled', (SCALE, 65536), None),
            ('pow_scaled', (SCALE+1, 0), None),
        ]:
            with self.subTest(name=name, args=args):
                result, ok = summary(name, list(map(word, args)))
                self.assertTrue(z3.is_true(z3.simplify(ok if expected is not None else z3.Not(ok))))
                if expected is not None:
                    self.assertEqual(z3.simplify(result).as_long(), expected)
