import random
import unittest
from pathlib import Path
from rb import dev, ir, paired
from rb.compiler import Compiler
from rb.language import Program

MAX=(1<<64)-1


def boundaries():
    for bit in (1,21,32,40,41,42,43,47,48,55,59,60,61,62,63,64):
        for d in (2**bit-1,2**bit,2**bit+1):
            if d>MAX:
                continue
            for a in {0,1,d//2,d-1,d}:
                for y in {0,1,d//2,d-1,d}:
                    for x in {0,1,d-1,d,MAX,MAX-1,1<<63}:
                        yield a,d,y,x
    yield 15973239398486777,569984235171564447,297935111006082548,1365934602215937405
    r=random.Random(28077)
    for _ in range(2048):
        d=r.randint(1,1<<r.randrange(1,64))
        yield r.randint(0,d),d,r.randint(0,d),r.getrandbits(64)


def build(live=True):
    c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
    c.live_alloc=c.compact_errors=True
    c.paired=live
    return c,c.build()[0]


class Paired(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.elf=build()

    def run_case(self,a,d,y,x):
        ok=d>0 and a<=d and y<=d
        want=[1,a*x//d,a*(d-y)//d,0,0,0] if ok else []
        names=['status','p','q','r','s','t']
        inputs=dict.fromkeys('abcdefghi',0)
        inputs.update(op=2,a=a,b=d,c=y,d=x)
        dev.simulate(self.c,self.elf,dict(inputs=inputs,accounts={'out':dict.fromkeys(names,MAX)},
                     status=0 if ok else 1,expect={'out.'+k:v for k,v in zip(names,want)}))

    def test_boundaries(self):
        for row in boundaries():
            self.run_case(*row)

    def test_errors(self):
        for row in [(0,0,0,MAX),(1,0,1,MAX),(2,1,0,1),(0,1,2,1),(MAX,MAX-1,0,MAX)]:
            self.run_case(*row)

    def test_match_is_guarded(self):
        c,old=build(False)
        self.assertNotEqual(self.elf,old)
        # Match runs before local calls are relocated by the linker.
        c.insns=[(*r[:4],0,r[5]) if r[0]==0x85 and r[2]==1 else r for r in c.insns]
        i=next(i for i in range(len(c.insns)) if paired.match(c.insns,i))
        for j in (0,1,2,8,16,21):
            code=c.insns.copy()
            code[i+j]=(0xb7,2,0,0,0,'mov r2, 0')
            self.assertIsNone(paired.match(code,i))


if __name__=='__main__':
    for i,(a,d,y,x) in enumerate(boundaries()):
        print(i,2,a,d,y,x,0,0,0,0,0,1,a*x//d,a*(d-y)//d,0,0,0,sep=',')
