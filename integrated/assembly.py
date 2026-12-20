"""Embedded handwritten sBPF. No Rootbit parser, code generator or optimizer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb.sbpf import Assembler,elf,FP,SHA256,CURVE_POINT,FIND_PDA,INVOKE
Path("bin/assembly").mkdir(parents=True,exist_ok=True)

def assemble(name,kind=43):
    a=Assembler()
    ld,st,ptr,mov,alu=a.load,a.store,a.pointer,a.mov,a.alu
    def imm(off,v):
        if v<2**31:a.emit(0x7a,FP,off=off,imm=v,text=f'st64 [r10{off:+d}], {v}')
        else:a.const(2,v);st(FP,off,2)
    def addr(off,r,d):
        ptr(2,r,d);st(FP,off,2)
    def guard(r,d,v,width=8):
        ld(2,r,d,width);a.check("!=",2,v,1)
    def equal(x,i,y,j):
        for k in range(0,32,8):
            ld(2,x,i+k);ld(3,y,j+k);a.check("!=",2,3,1,reg=True)
    def advance():
        ld(2,1,80);alu("+",2,10343);alu("&",2,-8);alu("+",1,2,reg=True)
    def literal(off,data):
        for k in range(0,len(data),8):imm(off+k,int.from_bytes(data[k:k+8],'little'))
    # Preserve account bases in r6-r9 across system calls.
    token=kind!=42
    guard(1,0,7 if token else 2)
    alu("+",1,8);mov(6,1);guard(6,1,1,1);advance()
    mov(7,1);guard(7,0,255,1);guard(7,2,1,1)
    guard(7,80,112 if token else 48);guard(7,88,kind)
    equal(7,96,6,8)
    alu("+",1,10448 if token else 10384)
    if token:
        for r in [8,9,4,5]:
            mov(r,1);guard(r,0,255,1);guard(r,2,1,1)
            guard(r,80,165);guard(r,196,1,1);alu("+",1,10504)
        guard(1,0,255,1);guard(1,3,1,1)
        key=bytes([6,221,246,225,215,101,161,147,217,203,225,70,206,235,121,172,28,180,133,237,95,91,55,145,58,140,245,133,126,255,0,169])
        for k in range(0,32,8):
            a.const(3,int.from_bytes(key[k:k+8],'little'))
            for r,d in [(1,8),(8,40),(9,40),(4,40),(5,40)]:
                ld(2,r,d+k);a.check("!=",2,3,1,reg=True)
        equal(7,136,8,8);equal(8,120,7,8);equal(8,88,9,88)
        equal(7,168,4,8);equal(4,120,7,8);equal(4,88,5,88)
        equal(9,120,6,8);equal(5,120,6,8)
        for k in range(0,32,8):
            ld(2,8,88+k);ld(3,4,88+k);a.branch("!=",2,3,"distinct",reg=True)
        a.jump(a.error(1));a.mark("distinct")
        st(FP,-464,1)
        advance()
    guard(1,0,24);guard(1,8,1);equal(7,40,1,32)
    st(FP,-8,1)
    # SHA-256 input descriptors at -96. The first three also sign the CPI.
    literal(-104,b"vault");literal(-128,b'ProgramDerivedAddress')
    addr(-96,FP,-104);imm(-88,5);addr(-80,6,8);imm(-72,32)
    addr(-64,FP,-136);imm(-56,1);addr(-48,1,32);imm(-40,32)
    addr(-32,FP,-128);imm(-24,21)
    for bump in (255,254,253):
        imm(-136,bump)
        if bump==253:a.mark("retry")
        ptr(1,FP,-96);a.const(2,5);ptr(3,FP,-168);a.syscall(SHA256)
        a.check("!=",0,0,1)
        a.const(1,0);ptr(2,FP,-168);ptr(3,FP,-135);a.syscall(CURVE_POINT)
        a.branch("==",0,1,"found");a.check("!=",0,0,1)
    ld(2,FP,-136,1);alu("-",2,1);st(FP,-136,2,1)
    a.repeat_bounds[len(a.insns)]=252
    a.branch("!=",2,0,"retry")
    ptr(1,FP,-96);a.const(2,2);ld(3,FP,-48);ptr(4,FP,-168);ptr(5,FP,-136)
    a.syscall(FIND_PDA);a.check("!=",0,0,1)
    a.mark("found");equal(7,8,FP,-168)
    # r5=n, r4=x, r3=y, r0=v, r2=q
    ld(1,FP,-8);ld(5,1,16);ld(0,7,128);ld(4,8,152);ld(3,8,10504*2+152)
    for r in [5,0,4,3]:
        a.check("==",r,0,1);a.check(">",r,1000000,1)
    def op(sym,x,y):alu(sym,x,y,reg=True)
    mov(2,5)
    if name=="swap":
        alu("*",2,997);alu("*",4,1000);op("+",4,2);op("*",2,3);op("/",2,4)
        mov(4,5);alu("*",4,3);alu("/",4,1000);op("+",0,4)
    if name=="stake":
        op("*",2,0);op("/",2,4);op("+",0,2)
    if name=="repay":
        a.check(">",5,0,1,reg=True);op("*",2,3);op("/",2,0);op("-",0,5)
    if name=="fill":
        mov(4,5);alu("%",4,10);a.check("!=",4,0,1);alu("/",2,10)
        a.check(">",2,0,1,reg=True);op("-",0,2)
    ld(4,1,24);a.check("==",2,0,1);a.check("<",2,4,1,reg=True);a.check(">",2,3,1,reg=True)
    ld(4,8,31512+152);op("+",4,2);a.check("<",4,2,1,reg=True)
    st(7,128,0);st(FP,-472,2)
    imm(-184,3);st(FP,-183,5)
    addr(-200,FP,-96);imm(-192,3)
    ld(2,FP,-464);alu("+",2,8);st(FP,-456,2)
    addr(-448,FP,-248);imm(-440,3);addr(-432,FP,-184);imm(-424,9)
    for leg,regs in enumerate([(9,8,6),(8,9,7)]):
        if leg:
            ld(2,FP,-472);st(FP,-183,2);alu("+",8,21008);alu("+",9,21008)
        for i,r in enumerate(regs):
            info=-416+56*i
            meta=-248+16*i
            ptr(2,r,8);st(FP,meta,2);st(FP,info,2)
            if not leg:imm(meta+8,256 if i==2 else 1)
            alu("+",2,64);st(FP,info+8,2)
            if i==2:ld(3,r,80);st(FP,info+16,3)
            elif not leg:imm(info+16,165)
            alu("+",2,16);st(FP,info+24,2)
            alu("-",2,48);st(FP,info+32,2)
            if not leg:imm(info+40,0)
            ld(3,r,1,4);st(FP,info+48,3)
        a.const(5,leg);ptr(4,FP,-200);a.const(3,3);ptr(2,FP,-416);ptr(1,FP,-456)
        a.syscall(INVOKE)
        if not leg:a.check("!=",0,0,1)
    a.emit(0x95,text="exit")
    code,listing=a.link()
    Path(name+".asm").write_text(listing)
    Path("bin/assembly/"+name+".so").write_bytes(elf(code))
for name in ("swap","stake","repay","fill"):assemble(name)
