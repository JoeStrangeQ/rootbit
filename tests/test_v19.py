import json
import random
import unittest
from importlib.util import find_spec
from pathlib import Path

from rb import dev, ir
from rb.compiler import Compiler
from rb.language import Program
from rb.profile import analyze
from rb.ratio import SCALE

MAX=2**64-1


def build(expr, contract=''):
    text=f"""program ratio
input a:u64 b:u64 d:u64
account state mut owned value:u64
{contract}
state.value = {expr}
accept"""
    compiler=Compiler(Program(ir.encode(text)))
    binary,_=compiler.build()
    return compiler,binary


class Ratios(unittest.TestCase):
    def test_division_digits(self):
        rng=random.Random(190019)
        cases=[(rng.getrandbits(64),rng.getrandbits(64),rng.getrandbits(64)) for _ in range(250)]
        for shift in range(64):
            for d in [2**shift-1,2**shift,2**shift+1]:
                cases.extend([(MAX,d,d),(MAX,d-1 if d else 0,d),(0,0,d)])
        for fn in ('muldiv','muldiv_up','muldiv_strict'):
            c,binary=build(fn+'(a,b,d)')
            for a,b,d in cases:
                n=a*b+{'muldiv':0,'muldiv_up':d-1,'muldiv_strict':-1}[fn]
                valid=d!=0 and 0<=n//d<=MAX
                dev.simulate(c,binary,dict(inputs=dict(a=a,b=b,d=d),
                    accounts=dict(state=dict(value=42)),status=0 if valid else 11,
                    expect={'state.value':n//d if valid else 42}))

    def test_fused_source(self):
        self.assertEqual(build('narrow(a*b/d)')[1],build('muldiv(a,b,d)')[1])

    def test_nested_calls_and_budget(self):
        c,binary=build('muldiv(pow_scaled(a,b),a,d)')
        audit=analyze(c)
        for b in (0,1,2,3,31,65535):
            a=SCALE-157
            power=a
            result=SCALE
            for bit in range(16):
                if b & (1<<bit):result=result*power//SCALE
                power=power*power//SCALE
            dev.simulate(c,binary,dict(inputs=dict(a=a,b=b,d=SCALE),
                accounts=dict(state=dict(value=0)),status=0,
                expect={'state.value':result*a//SCALE},max_local_cu=audit['max_instructions']))

    @unittest.skipUnless(find_spec('z3'),'install the verify extra')
    def test_proofs(self):
        from rb.wideproof import prove
        self.assertEqual(prove()['obligations'],json.loads(Path('verified/wide.json').read_text())['obligations'])
        c,_=build('muldiv(a,b,d)','ensures state.value == 7\nrequire a == 5\nrequire b == 3\nrequire d == 2')
        self.assertEqual(c.verification['status'],'proved')
        with self.assertRaisesRegex(ValueError,'counterexample'):
            build('muldiv_up(a,b,d)','ensures state.value == 7\nrequire a == 5\nrequire b == 3\nrequire d == 2')
