import unittest
from importlib.util import find_spec
from rb import dev, ir
from rb.language import Program
from rb.compiler import Compiler


class Wide(unittest.TestCase):
    def test_product(self):
        source = """program product
input a:u64 b:u64
account state mut owned value:u128
state.value = a*b
accept
"""
        c = Compiler(Program(ir.encode(source)))
        binary, _ = c.build()
        m = 2**64 - 1
        state = {"value__rb17lo":0, "value__rb17hi":0}
        dev.simulate(c,binary,dict(inputs=dict(a=m,b=m),accounts=dict(state=state),
                                   status=0,expect={"state.value__rb17lo":1,"state.value__rb17hi":m-1}))

    def test_narrow(self):
        source = """program product
input a:u64 b:u64
account state mut owned value:u64
let x:u128 = a*b
state.value = narrow(x)
accept
"""
        c = Compiler(Program(ir.encode(source)))
        binary, _ = c.build()
        for n,status,result in [(2,0,4),(2**32,13,0)]:
            dev.simulate(c,binary,dict(inputs=dict(a=n,b=n),accounts=dict(state=dict(value=0)),
                                       status=status,expect={"state.value":result}))

    def test_literal_too_large(self):
        with self.assertRaisesRegex(ValueError,"literal out of range"):
            ir.encode(f"program p\naccount s mut owned x:u128\ns.x = {2**128}\naccept")


@unittest.skipUnless(find_spec("z3"), "install the verify extra")
class BranchProof(unittest.TestCase):
    def test_change_condition(self):
        from rb.equiv import compare, validate
        blob = ir.encode("""program choose
input x:u64
account state mut owned value:u64
ensures state.value <= 2
if x == 7
state.value = 1
else
state.value = 2
end
accept
""")
        c = Compiler(Program(blob))
        binary, _ = c.build()
        proof = compare(blob,c,binary)
        self.assertEqual(proof['after']['ir_paths'],2)
        changed = bytearray(binary)
        pc = next(i for i,row in enumerate(c.insns) if row[0]==0x55 and row[4]==7)
        changed[120+8*pc+4] = 6
        with self.assertRaisesRegex(ValueError,'counterexample'):
            validate(blob,c,bytes(changed))
