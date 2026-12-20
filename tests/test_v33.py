import hashlib
import json
import unittest
from pathlib import Path
from rb import dev, ir
from rb.language import Program
from rb.compiler import Compiler
from rb.tuned import refine,arithmetic,MAX


class CompactWide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
        c.compact_wide=c.precision=c.tuned=c.global_alloc=c.adaptive=c.compact_errors=c.paired=c.live_alloc=True
        cls.binary=c.build()[0]

    def test_translation(self):
        report=json.loads(Path('compare/compact33-proof.json').read_text())
        self.assertEqual([x['operation'] for x in report['arms']],[1,2,5,6,9,10,11,12,14])
        digest=hashlib.sha256(self.binary).hexdigest()
        self.assertIn(digest+'  bin/rootbit/full.so',Path('compare/compact33.sha256').read_text().splitlines())
        for x in report['arms']:self.assertEqual(x['elf_sha256'],digest)

    def test_profile(self):
        from rb.profile import analyze
        report=analyze(self.c)
        self.assertEqual(report["elf_bytes"],len(self.binary))
        self.assertGreaterEqual(report["max_instructions"],724)

    def test_all_outputs(self):
        report=json.loads(Path("compare/compact33-proof.json").read_text())
        self.assertEqual([x["operation"] for x in report["output_checks"]],list(range(1,15)))
        self.assertLess(len(self.binary),9300)

    def test_intervals(self):
        intervals=[(0,0),(0,1),(1,7),(8,10),(MAX-2,MAX),(0,MAX)]
        for left in intervals:
            for right in intervals:
                for x in set(left):
                    for y in set(right):
                        for op,ok in [(21,x==y),(85,x!=y),(165,x<y),(181,x<=y),(37,x>y),(53,x>=y)]:
                            if ok:
                                a,b=refine(op,left,right)
                                self.assertTrue(a<=x<=b)
                        for op,val in [(7,x+y),(23,x-y),(39,x*y),(87,x&y),(55,x//(y or 1)),(151,x%(y or 1))]:
                            a,b=arithmetic(op,left,right)
                            self.assertTrue(a<=val&MAX<=b)

    def test_state(self):
        accounts={'out':dict.fromkeys(['status','p','q','r','s','t'],MAX)}
        for row in Path('tests/v30_vectors.csv').read_text().splitlines():
            _,op,*values=map(int,row.split(','))
            inputs=dict(zip('abcdefghi',values[:9]),op=op)
            expected={'out.'+k:v for k,v in zip(accounts['out'],values[9:])}
            dev.simulate(self.c,self.binary,dict(inputs=inputs,accounts=accounts,status=0,expect=expected))
        for op in (0,15,64,1<<32,MAX):
            inputs['op']=op
            dev.simulate(self.c,self.binary,dict(inputs=inputs,accounts=accounts,status=1))

    def test_compact_cuts_reject_mutations(self):
        import struct
        from rb.helperproof import compact_cuts
        raw=list(struct.iter_unpack('<BBhi',self.binary[120:]))
        code=raw[self.c.labels['power']:]
        width=self.c.labels['ratio']-self.c.labels['power']
        compact_cuts(code,width)
        for i in (60,62,100,146):
            altered=code.copy()
            altered[width+i]=(183,0,0,0)
            with self.assertRaises(ValueError):compact_cuts(altered,width)
