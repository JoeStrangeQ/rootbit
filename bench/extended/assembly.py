"""Embedded handwritten sBPF. No Rootbit parser, code generator or optimizer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from rb.sbpf import Assembler,elf,FP,SHA256,CURVE_POINT,FIND_PDA,INVOKE

def assemble(name,kind):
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
    guard(1,0,5 if token else 2)
    alu("+",1,8);mov(6,1);guard(6,1,1,1);advance()
    mov(7,1);guard(7,0,255,1);guard(7,2,1,1)
    guard(7,80,112 if token else 48);guard(7,88,kind)
    equal(7,96,6,8)
    alu("+",1,10448 if token else 10384)
    if token:
        for r in [8,9]:
            mov(r,1);guard(r,0,255,1);guard(r,2,1,1)
            guard(r,80,165);guard(r,196,1,1);alu("+",1,10504)
        guard(1,0,255,1);guard(1,3,1,1)
        key=bytes([6,221,246,225,215,101,161,147,217,203,225,70,206,235,121,172,28,180,133,237,95,91,55,145,58,140,245,133,126,255,0,169])
        for k in range(0,32,8):
            a.const(3,int.from_bytes(key[k:k+8],'little'))
            for r,d in [(1,8),(8,40),(9,40)]:
                ld(2,r,d+k);a.check("!=",2,3,1,reg=True)
        equal(7,136,8,8);equal(8,120,7,8);equal(8,88,9,88)
        advance()
    guard(1,0,16);equal(7,40,1,24)
    st(FP,-8,1)
    # SHA-256 input descriptors at -96. The first three also sign the CPI.
    literal(-104,name.encode());literal(-128,b'ProgramDerivedAddress')
    addr(-96,FP,-104);imm(-88,len(name));addr(-80,6,8);imm(-72,32)
    addr(-64,FP,-136);imm(-56,1);addr(-48,1,24);imm(-40,32)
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
    ld(1,FP,-8);ld(4,1,8);ld(5,1,16);a.check("==",5,0,1)
    ld(0,7,128)
    if token:
        if kind==43:equal(9,120,6,8)
        a.branch("==",4,2,"out")
    a.check("!=",4,1,1)
    if kind==44:
        equal(9,120,6,8);a.check("!=",0,0,1);st(7,128,5)
    else:
        alu("+",0,5,reg=True);a.check("<",0,5,1,reg=True);st(7,128,0)
    if token:
        # Normalize transfer direction. r9 source, r8 destination, r6 signer.
        a.const(4,0);a.jump("transfer")
        a.mark("out")
        if kind==44:
            equal(9,8,7,168);a.check("!=",0,5,1,reg=True);a.const(0,0)
        else:
            a.check("<",0,5,1,reg=True);alu("-",0,5,reg=True)
        st(7,128,0);mov(6,7);mov(7,9);mov(9,8);mov(8,7);a.const(4,1)
        a.mark("transfer")
        imm(-184,3);st(FP,-183,5)
        addr(-200,FP,-96);imm(-192,3)
        for i,r in enumerate((9,8,6)):
            info=-416+56*i
            meta=-248+16*i
            ptr(2,r,8);st(FP,meta,2);st(FP,info,2);imm(meta+8,256 if i==2 else 1)
            alu("+",2,64);st(FP,info+8,2)
            ld(3,r,80);st(FP,info+16,3)
            alu("+",2,16);st(FP,info+24,2)
            alu("-",2,48);st(FP,info+32,2)
            imm(info+40,0);ld(3,r,1,4);st(FP,info+48,3)
        # The higher-address token account is followed by the program.
        mov(2,8);a.branch(">",8,9,"higher",reg=True);mov(2,9);a.mark("higher")
        alu("+",2,10512);st(FP,-456,2)
        addr(-448,FP,-248);imm(-440,3);addr(-432,FP,-184);imm(-424,9)
        mov(5,4);ptr(4,FP,-200);a.const(3,3);ptr(2,FP,-416);ptr(1,FP,-456)
        a.syscall(INVOKE);a.emit(0x95,text="exit")
    code,listing=a.link()
    Path(name+".asm").write_text(listing)
    Path("../bin/assembly/"+name+".so").write_bytes(elf(code))
for i,g in enumerate(("counter","vault","escrow")):assemble(g,42+i)
