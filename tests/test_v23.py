from importlib.util import find_spec
from itertools import product
import unittest
from rb import ir, dev
from rb.language import Program
from rb.compiler import Compiler
from rb.fixture import writable_state
from compare.extended import paired


class Extended(unittest.TestCase):
    def test_tied_cases_are_not_wins(self):
        data = paired({'rootbit':[1,2,3], 'a':[2,3,2], 'b':[3,2,4]})
        self.assertEqual((data['wins'],data['ties'],data['losses']), (1,1,1))
        self.assertEqual(data['metrics']['rootbit']['p95'],3)
        with self.assertRaises(ValueError):
            paired({'rootbit':[1], 'a':[2,3]})

    @unittest.skipUnless(find_spec('z3'), 'requires z3')
    def test_cutpoint_bindings(self):
        import z3
        from rb.helperproof import link_edge
        from rb.branches import word
        a,b = z3.BitVecs('a b',64)
        entry = {1:a,2:a,3:a*2,4:word(9)}
        edge = {1:b,2:b,3:b*2,4:word(9)}
        link_edge(edge,entry)
        for reg in entry:
            with self.assertRaises(ValueError):
                link_edge({**edge,reg:edge[reg]+1},entry)
        with self.assertRaises(ValueError):
            link_edge({},entry)

    def test_ratio_boundaries(self):
        top=(1<<64)-1
        points=[0,1,2,(1<<32)-1,1<<32,(1<<32)+1,1<<63,top-1,top]
        for op in ('muldiv','muldiv_up','muldiv_strict'):
            program=Program(ir.encode(f"""program edge
input a:u64 b:u64 d:u64
account state mut owned value:u64
state.value = {op}(a,b,d)
accept
"""))
            c=Compiler(program)
            c.compact_errors=True
            elf=c.build()[0]
            for a,b,d in product(points,repeat=3):
                bias={'muldiv':0,'muldiv_up':d-1,'muldiv_strict':-1}[op]
                q=(a*b+bias)//d if d else -1
                accepted=0<=q<=top
                case=dict(inputs=dict(a=a,b=b,d=d),accounts={'state':{'value':19}},
                          status=0 if accepted else 1,expect={'state.value':q if accepted else 19})
                trace=dev.simulate(c,elf,case)
                self.assertEqual(writable_state(program,trace['state']),
                                 [('state',(q if accepted else 19).to_bytes(8,'little'))])

    def test_short_power(self):
        program=Program(ir.encode("""program power
input base:u64 exponent:u64
account state mut owned value:u64
state.value = pow_scaled(base,exponent)
accept
"""))
        c=Compiler(program)
        self.assertTrue(c.short_power)
        c.compact_errors=True
        elf=c.build()[0]
        scale=10**18
        for base, exponent in product([0,1,scale//100,scale-1,scale,scale+1],
                                      [0,1,2,3,4,128,65535,65536]):
            valid=base<=scale and exponent<=65535
            result,factor,n=scale,base,exponent
            while n and valid:
                if n&1:
                    result=result*factor//scale
                factor=factor*factor//scale
                n//=2
            dev.simulate(c,elf,dict(inputs=dict(base=base,exponent=exponent),
                accounts={'state':{'value':19}},status=0 if valid else 1,
                expect={'state.value':result if valid else 19}))

    @unittest.skipUnless(find_spec('z3'), 'requires z3')
    def test_corrupted_limb_cannot_be_lifted(self):
        import z3
        from rb.cutproof import link
        from rb.branches import word
        h,l,d = z3.BitVecs('hi lo d',64)
        b=1<<32
        out={3:z3.UDiv(d,b),4:z3.URem(d,b),2:h,6:z3.UDiv(l,b),0:z3.URem(l,b)}
        init={0:l,2:h,4:d}
        link(94,init,[(True,102,out)])
        out[0]=out[0]+word(1)
        with self.assertRaises(ValueError):
            link(94,init,[(True,102,out)])
