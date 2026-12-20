"""Handwritten sBPF macros with mechanically expanded scalar expressions."""
from generate import args,fields,body,symbols,ast,Path,sys
from rb.sbpf import Assembler,elf

a=Assembler()
mov,imm,alu,j,mark=a.mov,a.const,a.alu,a.branch,a.mark
def rr(op,d,s):alu(op,d,s,reg=True)
def jr(op,d,s,label):j(op,d,s,label,reg=True)
def call(label):a.emit(0x85,src=1,text='local '+label)
def done():a.emit(0x95,text='exit')

# The output is a fixed, owned 48-byte account. r6 preserves the loader base.
mov(6,1)
for off,w,v in ((0,8,1),(10,1,1),(88,8,48),(10392,8,80)):
    a.load(2,6,off,w)
    j('!=',2,v,'fail')
for i in range(0,32,8):
    a.load(2,6,48+i)
    a.load(3,6,10480+i)
    jr('!=',2,3,'fail')
a.load(7,6,10400)
slots={}
def load(n,d):
    if isinstance(n,ast.Constant):imm(d,n.value)
    elif n.id=='op':mov(d,7)
    elif n.id in args:a.load(d,6,10400+8*args.index(n.id))
    else:a.load(d,10,slots[n.id])
def pair(x,y):
    if isinstance(y,(ast.Name,ast.Constant)):
        value(x)
        load(y,3)
    else:
        value(y)
        saved=a.reserve(8)
        a.store(10,saved,2)
        value(x)
        a.load(3,10,saved)
        a.frame-=8
def value(n):
    if isinstance(n,ast.Call):
        name=n.func.id
        if name!='pow_scaled':
            value(n.args[2])
            off=a.reserve(8)
            a.store(10,off,2)
        pair(*n.args[:2])
        if name!='pow_scaled':
            a.load(4,10,off)
            a.frame-=8
            imm(5,dict(muldiv=0,muldiv_up=1,muldiv_strict=2)[name])
        call('power' if name=='pow_scaled' else 'wide')
        j('!=',5,0,'fail')
        mov(2,0)
    elif isinstance(n,ast.BinOp):
        pair(n.left,n.right)
        op=symbols[type(n.op)]
        if op=='-':jr('<',2,3,'fail')
        if op in ('/','%'):j('==',3,0,'fail')
        if op=='*':
            skip=a.label()
            j('==',3,0,skip)
            imm(4,-1)
            rr('/',4,3)
            jr('>',2,4,'fail')
            mark(skip)
        rr(op,2,3)
        if op=='+':jr('<',2,3,'fail')
    else:load(n,2)

stack=[]
for _,row in body:
    h=row[0]
    if h in ('if','require'):
        target='fail'
        if h=='if':
            target=a.label()
            stack.append(target)
        n=row[1]
        op={'==':'!=','>':'<=','<':'>=','>=':'<','<=':'>'}[symbols[type(n.ops[0])]]
        rhs=n.comparators[0]
        if isinstance(rhs,ast.Constant) and rhs.value<2**31:
            if isinstance(n.left,ast.Name) and n.left.id=='op':j(op,7,rhs.value,target)
            else:
                value(n.left)
                j(op,2,rhs.value,target)
        else:
            pair(n.left,rhs)
            jr(op,2,3,target)
    elif h=='end':mark(stack.pop())
    elif h=='else':
        dest=a.label()
        a.jump(dest)
        mark(stack.pop())
        stack.append(dest)
    else:
        value(row[-1])
        if h=='out':a.store(6,96+8*fields.index(row[2]),2)
        else:
            key=row[1] if h in ('var','let') else h
            if key not in slots:slots[key]=a.reserve(8)
            a.store(10,slots[key],2)
a.finish(0)
mark('fail')
a.finish(1)

# Fixed-point exponentiation by squaring. The nested call preserves r6-r9.
mark('power')
imm(9,10**18)
mov(6,9)
mov(7,2)
mov(8,3)
mark('bit')
j('==',8,0,'powdone')
mov(2,8)
alu('&',2,1)
j('==',2,0,'next')
mov(2,6)
mov(3,7)
mov(4,9)
imm(5,0)
call('wide')
j('!=',5,0,'bad')
mov(6,0)
mark('next')
alu('/',8,2)
j('==',8,0,'powdone')
mov(2,7)
mov(3,7)
mov(4,9)
imm(5,0)
call('wide')
j('!=',5,0,'bad')
mov(7,0)
a.repeat_bounds[len(a.insns)]=16
a.jump('bit')
mark('powdone')
mov(0,6)
imm(5,0)
done()

# 32-bit schoolbook product in r7:r0, then restoring division.
mark('wide')
j('==',4,0,'bad')
imm(9,2**32)
mov(6,2)
rr('%',6,9)
rr('/',2,9)
mov(7,3)
rr('%',7,9)
rr('/',3,9)
mov(0,6)
rr('*',0,7)
rr('*',6,3)
rr('*',3,2)
rr('*',7,2)
for reg in (6,7):
    mov(8,reg)
    rr('*',8,9)
    rr('/',reg,9)
    rr('+',3,reg)
    rr('+',0,8)
    ok=a.label()
    jr('>=',0,8,ok)
    alu('+',3,1)
    mark(ok)
mov(7,3)
j('==',5,0,'divide')
j('==',5,1,'roundup')
j('!=',0,0,'decrement')
j('==',7,0,'bad')
alu('-',7,1)
mark('decrement')
alu('-',0,1)
a.jump('divide')
mark('roundup')
mov(8,4)
alu('-',8,1)
rr('+',0,8)
jr('>=',0,8,'divide')
alu('+',7,1)
mark('divide')
jr('>=',7,4,'bad')
j('!=',7,0,'long')
rr('/',0,4)
a.jump('success')
mark('long')
imm(6,64)
imm(8,1<<63)
mark('step')
mov(2,7)
rr('+',7,7)
jr('<',0,8,'zero')
alu('+',7,1)
mark('zero')
rr('+',0,0)
jr('>=',2,8,'take')
jr('<',7,4,'skip')
mark('take')
rr('-',7,4)
alu('+',0,1)
mark('skip')
alu('-',6,1)
a.repeat_bounds[len(a.insns)]=63
j('!=',6,0,'step')
mark('success')
imm(5,0)
done()
mark('bad')
imm(5,1)
done()
for pc,(op,d,s,off,num,label) in enumerate(a.insns):
    if op==0x85:a.insns[pc]=(op,d,s,off,a.labels[label.split()[1]]-pc-1,label)
code,listing=a.link()
dest=Path(sys.argv[1])
(dest/'bin/assembly/full.so').write_bytes(elf(code))
(dest/'src/full.asm').write_text(listing)
