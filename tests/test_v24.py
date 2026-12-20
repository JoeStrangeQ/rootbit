import unittest
from pathlib import Path
from rb import dev, ir, lsp
from rb.compiler import Compiler
from rb.language import Program

SOURCE=Path('examples/v24/deposit.root').read_text()


def compile_source(text, compact=False):
    compiler=Compiler(Program(ir.encode(text)))
    compiler.compact_errors=compact
    return compiler,compiler.build()[0]


class NamedErrors(unittest.TestCase):
    def test_numeric_compatibility(self):
        numeric='\n'.join(line for line in SOURCE.splitlines() if not line.startswith('error '))
        numeric=numeric.replace('InvalidAmount','100').replace('CapacityExceeded','101')
        for compact in (False,True):
            c,binary=compile_source(SOURCE,compact)
            self.assertEqual(binary,compile_source(numeric,compact)[1])
            for amount,total,status in [(0,0,100),(1,999999,0),(2,999999,101),((1<<64)-1,0,101)]:
                dev.simulate(c,binary,dict(inputs=dict(amount=amount),accounts={'state':dict(total=total)},
                    status=status,expect={'state.total':total if status else total+amount}))

    def test_diagnostics(self):
        for replacement,reason in [('error InvalidAmount = 99','duplicate error'),
                ('error TooLarge = 100','already names'),('error Bad = 15','16..'),
                ('error Bad = 2147483648','16..'),('error Bad = -2','decimal_code')]:
            row=lsp.diagnostics(SOURCE.replace('error CapacityExceeded = 101',replacement))[0]
            self.assertEqual(row['range']['start']['line'],2)
            self.assertIn(reason,row['message'])
        with self.assertRaisesRegex(ValueError,'line 6: unknown error Typo'):
            compile_source(SOURCE.replace('else InvalidAmount','else Typo'))
        with self.assertRaisesRegex(ValueError,'before statements'):
            compile_source(SOURCE.replace('accept','error Late = 23\naccept'))

    def test_editor_and_loops(self):
        self.assertIn('InvalidAmount',lsp.completions(SOURCE,'require amount > 0 else '))
        loop=SOURCE.replace('require amount > 0 else InvalidAmount',
            'for i in 0..2\nrequire amount > i else InvalidAmount # else Ignore\ndone')
        compile_source(loop)
        compile_source(SOURCE.replace('error InvalidAmount = 100','error InvalidAmount = 2147483647'))

    def test_library(self):
        from rb.project import validate
        validate(b'error Limit = 23')
        with self.assertRaises(ValueError):
            validate(b'error = 23')
        with self.assertRaises(ValueError):
            validate(b'error Duplicate = 23\nerror Twice = 23')
