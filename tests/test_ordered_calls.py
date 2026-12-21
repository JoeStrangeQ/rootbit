"""Error precedence and bounded remainder regressions for the v3.5 branch."""
import unittest

import z3
from rb import branches, dev, ir
from rb.compiler import Compiler
from rb.language import Program


HEADER = """program ordered
input x:u64 y:u64
account s mut owned result:u64
fn valid(a)
    require a > 0 else 6000
    return a
end
fn add(a,b)
    return a + b
end
"""


def compile_body(body, optimize=True):
    compiler = Compiler(Program(ir.encode(HEADER + body + '\naccept\n')), optimize)
    return compiler, compiler.build()[0]


def execute(compiled, x, y, status, result=17):
    return dev.simulate(*compiled, dict(inputs=dict(x=x, y=y),
                        accounts={'s': {'result': 17}}, status=status,
                        expect={'s.result': result}))


class OrderedCalls(unittest.TestCase):
    def test_first_failure(self):
        for opt in (False, True):
            for expr, status in [('x / y + valid(x)', 11), ('valid(x) + x / y', 6000),
                                 ('add(x / y, valid(x))', 11), ('add(valid(x), x / y)', 6000),
                                 ('add(x + 1, valid(y))', 11)]:
                with self.subTest(opt=opt, expr=expr):
                    x = 2**64 - 1 if 'x + 1' in expr else 0
                    execute(compile_body('s.result = ' + expr, opt), x, 0, status)

    def test_condition_order(self):
        for body in ['require x / y < valid(x)', 'if x / y < valid(x)\ns.result = y\nend']:
            execute(compile_body(body), 0, 0, 11)

    def test_unchosen_branch_and_success(self):
        prog = compile_body('if x > 0\ns.result = add(x / y, valid(x))\nelse\ns.result = 1\nend')
        execute(prog, 0, 0, 0, 1)
        execute(prog, 6, 2, 0, 9)
        execute(prog, 6, 0, 11)


class BoundedRemainder(unittest.TestCase):
    def test_identity(self):
        x, d = z3.Ints('x d')
        solver = z3.Solver()
        solver.set(timeout=3000)
        solver.add(x >= 0, x < d, d < 2**64, x % d != x)
        self.assertEqual(solver.check(), z3.unsat)

    def test_optimized_elf(self):
        body = 'require x < 10000\ns.result = x'
        c, elf = compile_body(body + ' % 10000')
        self.assertEqual(elf, compile_body(body)[1])
        self.assertEqual(branches.validate(c.p, elf)['status'], 'proved')
        execute((c, elf), 9999, 0, 0, 9999)
        execute((c, elf), 10000, 0, 13)

    def test_bounds_do_not_leak(self):
        for guard in ['', 'require x <= 10000\n', 'if y > 0\nrequire x < 10000\nend\n']:
            execute(compile_body(guard+'s.result = x % 10000'), 10000, 0, 0, 0)
        execute(compile_body('s.result = x % 0'), 1, 0, 11)
