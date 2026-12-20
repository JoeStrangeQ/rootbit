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
