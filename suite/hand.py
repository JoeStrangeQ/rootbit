"""Handwritten embedded sBPF assembly. r1 buffer, r2..5 x,y,z,v, r6 op.
r2 is also the result register. Only the instruction encoder is shared."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb.sbpf import Assembler,elf

def header(a):
    a.const(0,1)
    for off,width,val in [(0,8,1),(10,1,1),(88,8,16),(96,8,42),(10360,8,33),(10368,1,1)]:
        a.load(2,1,off,width)
        a.branch("!=",2,val,"fail")
    for i in range(0,32,8):
        a.load(2,1,48+i)
        a.load(3,1,10401+i)
        a.branch("!=",2,3,"fail",reg=True)
    for r,off in [(2,10377),(3,10385),(4,10393),(5,104)]:
        a.load(r,1,off)
        if r!=5:a.branch("==",r,0,"fail")
        a.branch(">",r,10000,"fail")
    a.load(6,1,10369)
    a.branch(">",6,3,"fail")
    for i in range(3):a.branch("==",6,i,str(i))

def kernel(g):
    a=Assembler()
    header(a)
    def op(code,d,s):a.alu(code,d,s,reg=True)
    def imm(code,d,n):a.alu(code,d,n)
    def j(code,d,s,label="save"):a.branch(code,d,s,label,reg=True)
    mov=a.mov
    def case(i):
        a.jump("save")
        a.mark(str(i))
    # Fall through to case 3. Remaining cases in ascending order.
    if g=="arithmetic":
        op("%",2,3)
        case(0);op("+",2,3)
        case(1);op("*",2,3)
        case(2);op("/",2,3)
    elif g=="flags":
        op("&",2,4);imm("^",4,65535);op("&",3,4);op("|",2,3)
        case(0);op("&",2,3)
        case(1);op("|",2,3)
        case(2);op("^",2,3)
    elif g=="order":
        op("+",2,3);j("<",2,4);mov(2,4)
        case(0);j("<",2,3);mov(2,3)
        case(1);j(">",2,3);mov(2,3)
        case(2);j("<",2,3,"reverse");op("-",2,3)
        a.jump("save");a.mark("reverse");op("-",3,2);mov(2,3)
    elif g=="pricing":
        op("+",3,2);imm("*",2,10000);op("/",2,3)
        case(0);op("+",4,2);op("*",2,3);op("/",2,4)
        case(1);op("*",2,3);imm("/",2,10000)
        case(2);imm("*",2,10000);op("+",2,3);imm("-",2,1);op("/",2,3)
    elif g=="ledger":
        op("^",2,5);op("&",2,3);op("^",2,5)
        case(0);op("+",2,5)
        case(1);j("<",5,2,"zero");op("-",5,2);mov(2,5)
        a.jump("save");a.mark("zero");a.const(2,0)
        case(2);mov(2,5);op("*",2,3);imm("/",2,10000);op("+",2,5)
    elif g=="allocation":
        op("%",2,3)
        case(0);op("*",2,3);op("/",2,4)
        case(1);op("*",2,3);op("+",2,4);imm("-",2,1);op("/",2,4)
        case(2);j(">=",3,4);op("*",2,3);op("/",2,4)
    elif g=="statistics":
        imm("*",5,3);op("+",2,5);imm("/",2,4)
        case(0);op("+",2,3);op("+",2,4);imm("/",2,3)
        case(1);op("*",2,3);op("*",5,4);op("+",2,5);op("+",3,4);op("/",2,3)
        case(2);op("*",2,2);op("*",3,3);op("*",4,4);op("+",2,3);op("+",2,4)
    elif g=="risk":
        a.const(6,10000);op("-",6,3);op("*",2,6);imm("/",2,10000)
        case(0);op("+",3,4);imm("*",2,10000);op("/",2,3)
        case(1);op("*",3,2);imm("*",4,10000);a.const(2,1);j(">=",3,4);a.const(2,0)
        case(2);op("+",2,3);j("<=",2,5,"zero");op("-",2,5)
        a.jump("save");a.mark("zero");a.const(2,0)
    else:raise ValueError(g)
    a.jump("save");a.mark("fail");a.emit(0x95,text="exit")
    a.mark("save");a.store(1,104,2)
    return a.link()

out=Path("bin/assembly")
out.mkdir(parents=True,exist_ok=True)
for p in Path("src").glob("*/program.root"):
    code,listing=kernel(p.parent.name)
    (out/(p.parent.name+".so")).write_bytes(elf(code))
    (p.parent/"hand.asm").write_text(listing)
