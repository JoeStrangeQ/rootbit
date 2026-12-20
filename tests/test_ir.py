from pathlib import Path
import unittest
from rb import ir,codec
from rb.compiler import compile_program

ROOT=Path(__file__).resolve().parents[1]

class BinaryTests(unittest.TestCase):
    def test_compatibility(self):
        for p in (ROOT/'examples').glob('*.root'):
            src=p.read_text()
            old=codec.encode(src)
            new=ir.encode(src)
            self.assertTrue(new.startswith(b'RB\x06\x01'))
            self.assertEqual(compile_program(old)[0],(ROOT/"bench/bin/v061"/(p.stem+".so")).read_bytes())
            self.assertEqual(compile_program(new,False),compile_program(old,False))
            with self.assertRaises(ValueError):compile_program(new[:-1])

    def test_fold_and_faults(self):
        def build(e):
            return compile_program(ir.encode('program p\nlet k = '+e+'\naccept'))[0]
        self.assertEqual(build('2 + 3 * 5'),build('17'))
        for e in ['1 / 0','0 - 1','18446744073709551615 + 1']:
            self.assertGreater(len(build(e)),len(build('17')))
        with self.assertRaises(ValueError):build('missing')
    def test_unknown_operator(self):
        b=ir.encode('program p\nrequire 1 == 1\naccept')
        with self.assertRaises(ValueError):ir.decode(b[:-29]+b'\xff'+b[-28:])
    def test_suite_artifacts(self):
        for p in (ROOT/'suite/src').glob('*/program.root'):
            b=ir.encode(p.read_text())
            self.assertEqual(b,p.with_suffix('.rbb').read_bytes())
            self.assertEqual(compile_program(b)[0],(ROOT/'suite/bin/rootbit'/(p.parent.name+'.so')).read_bytes())
