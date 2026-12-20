"""Hand-authored sBPF assembly using only the shared assembler and ELF writer."""
from pathlib import Path
import sys
sys.path.insert(0,'..')
from rb.sbpf import Assembler,elf

def build(g,count):
    a=Assembler()
    # r1 buffer, r2/3/4 x/y/z, r5..8 ledger, r9 op then scratch, r0 temp
    def check(r,off,n,width=8):
        a.load(r,1,off,width);a.check('!=',r,n,1)
    for offset,n,w in [(0,1,8),(9,1,1),(10,1,1),(88,40,8),(96,42,8),(10384,33,8),(10392,1,1)]:
        check(2,offset,n,w)
    for i in range(0,32,8):
        a.load(2,1,48+i);a.load(3,1,10425+i);a.check('!=',2,3,1,reg=True)
    for r,off in enumerate([10401,10409,10417,104,112,120,128],2):
        a.load(r,1,off);a.check('>',r,1000000,1)
    a.check('==',2,0,1)
    a.load(9,1,10393);a.check('>=',9,count,1)
    for i in range(1,count):a.branch('==',9,i,str(i))
    def case(i):
        a.jump('done');a.mark(str(i))
    def put(i,r):a.store(1,104+8*i,r)
    def reject(r,cmp,s):a.check(cmp,r,s,1,reg=True)
    def zero(r):a.check('==',r,0,1)
    def op(r,k,s):a.alu(k,r,s,reg=True)
    mov=a.mov
    if g=='amm':
        for i,(src,dst,fee) in enumerate([(5,6,7),(6,5,8)]):
            if i:case(i)
            zero(5);zero(6);zero(3)
            mov(0,2);a.alu('*',0,9970)
            mov(9,src);a.alu('*',9,10000);op(9,'+',0)
            op(0,'*',dst);op(0,'/',9);reject(0,'<',3)
            op(src,'+',2);op(dst,'-',0);a.alu('*',2,30);a.alu('/',2,10000);op(fee,'+',2)
            put(0,5);put(1,6);put(2+i,fee)
    elif g=='staking':
        for i in range(3):
            if i:case(i)
            reject(4,'<',7);mov(0,4);op(0,'-',7);op(0,'*',5);a.alu('/',0,1000);op(6,'+',0)
            if i==2:
                reject(6,'<',2);reject(8,'<',2);op(6,'-',2);op(8,'-',2);put(3,8)
            else:
                if i:reject(5,'<',2)
                op(5,'-' if i else '+',2);put(0,5)
            put(1,6);put(2,4)
    elif g=='lending':
        reject(6,'<',2);op(5,'+',2);op(6,'-',2);put(0,5);put(1,6)
        case(1);reject(8,'<',2);op(7,'+',2);mov(0,7);a.alu('*',0,2);reject(0,'>',5)
        op(8,'-',2);put(2,7);put(3,8)
        case(2);reject(7,'<',2);op(7,'-',2);op(8,'+',2);put(2,7);put(3,8)
        case(3);reject(5,'<',2);op(5,'-',2);a.alu('*',7,2);reject(5,'<',7)
        op(6,'+',2);put(0,5);put(1,6)
    else:
        zero(3);a.check('!=',6,0,1);a.check('!=',8,0,1);put(0,3);put(1,2)
        case(1);zero(6);reject(3,'<=',5);a.check('!=',8,0,1);put(2,3);put(3,2)
        case(2);reject(3,'<',5);reject(6,'<=',2);op(6,'-',2);put(1,6)
        case(3);reject(3,'<',5);reject(6,'!=',2);put(0,7);put(1,8);a.const(0,0);put(2,0);put(3,0)
        case(4);reject(8,'!=',2);reject(7,'!=',3);a.const(0,0);put(2,0);put(3,0)
    a.mark('done')
    code,listing=a.link()
    Path('bin/assembly').mkdir(exist_ok=True)
    Path(f'bin/assembly/{g}.so').write_bytes(elf(code))
    Path(f'src/{g}/hand.asm').write_text(listing)
for g,n in [('amm',2),('staking',3),('lending',4),('book',5)]:build(g,n)
