"""Independent bit-vector semantics for fixed single-account branching kernels."""
import ast
import hashlib
import operator
import struct
import z3 as z
from .language import check, expression, SIZES
from .sbpf import ALU, LOAD, STORE, JUMPS, elf

MASK = (1 << 64) - 1
def word(n):
    return z.BitVecVal(n, 64)

compare = dict(zip(("==","!=",">",">=","<","<="),
                   (operator.eq,operator.ne,z.UGT,z.UGE,z.ULT,z.ULE)))
math = dict(zip(("+","-","*","/","%","&","|","^"),
                (operator.add,operator.sub,operator.mul,z.UDiv,z.URem,
                 operator.and_,operator.or_,operator.xor)))
symbols = dict(zip((ast.Eq,ast.NotEq,ast.Gt,ast.GtE,ast.Lt,ast.LtE,
                    ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Mod,ast.BitAnd,ast.BitOr,ast.BitXor),
                   [*compare,*math]))

def reference(program, env, widths):
    """Successful IR paths. Overflow and failed requirements remove a path."""
    active = [(env.copy(), z.BoolVal(True))]
    stack = []
    for _, row in program.body[:-1]:
        head = row[0]
        if head == 'else':
            other, _ = stack.pop()
            stack.append(([],active))
            active = other
            continue
        if head == 'end':
            other, done = stack.pop()
            active.extend(other if done is None else done)
            continue
        out, other = [], []
        for values, guard in active:
            def value(n):
                nonlocal guard
                if isinstance(n, (ast.Name,ast.Attribute)):
                    return values[ast.unparse(n)]
                if isinstance(n,ast.Constant):
                    check(type(n.value) is int and 0<=n.value<=MASK,'unsupported literal')
                    return word(n.value)
                if isinstance(n,ast.Compare):
                    check(len(n.ops)==1,'chained comparison')
                    return compare[symbols[type(n.ops[0])]](value(n.left),value(n.comparators[0]))
                check(isinstance(n,ast.BinOp),'unsupported scalar expression')
                a,b = value(n.left),value(n.right)
                op = symbols[type(n.op)]
                result = math[op](a,b)
                if op=='+':guard=z.And(guard,z.UGE(result,a))
                if op=='-':guard=z.And(guard,z.UGE(a,b))
                if op=='*':guard=z.And(guard,z.Extract(127,64,z.ZeroExt(64,a)*z.ZeroExt(64,b))==0)
                if op in ('/','%'):guard=z.And(guard,b!=0)
                return result
            if head in ('require','if'):
                pred = value(row[1])
                if head=='if':other.append((values.copy(),z.And(guard,z.Not(pred))))
                guard=z.And(guard,pred)
            elif head!='prove':
                check('=' in row,'unsupported branch statement')
                i=row.index('=')
                key=row[1] if head in ('let','var') else ast.unparse(expression(row[:i]))
                values[key]=value(expression(row[i+1:]))
                if widths.get(key)==1:guard=z.And(guard,z.ULE(values[key],255))
            out.append((values,guard))
        if head=='if':stack.append((other,None))
        active=out
    return active

def execute(code, memory, fields):
    reads={v:k for k,v in LOAD.items()}
    writes={v:k for k,v in STORE.items()}
    jumps={v:k for k,v in JUMPS.items()}
    alu={v:k for k,v in ALU.items()}
    pending=[(0,{},memory,z.BoolVal(True))]
    visits=0
    while pending:
        pc,regs,mem,guard=pending.pop()
        while True:
            visits+=1
            check(0<=pc<len(code) and visits<=20000,'branch validation limit')
            op,ds,off,imm=code[pc]
            d,s=ds&15,ds>>4
            pc+=1
            base=op & ~8
            check(d<=10 and s<=10,'invalid register')
            if op==0x95:
                yield mem,z.And(guard,regs[0]==0)
                break
            if op==5 or base in jumps:
                check(off>=0 and pc+off<len(code),'invalid jump')
                if op==5:
                    pc+=off
                    continue
                rhs=regs[s] if op&8 else word(imm)
                cond=compare[jumps[base]](regs[d],rhs)
                pending.append((pc+off,regs.copy(),mem.copy(),z.And(guard,cond)))
                guard=z.And(guard,z.Not(cond))
                continue
            if op in writes:
                loc=(d,off,writes[op])
                check(loc in fields or (d==10 and off in range(-4096,0,8) and writes[op]==8),'invalid store')
                mem[loc]=regs[s] & ((1<<(8*writes[op]))-1)
                continue
            check(d not in (1,10),'changed base register')
            if op in reads:regs[d]=mem[s,off,reads[op]]
            elif op==0xbf:regs[d]=regs[s]
            elif op==0xb7:regs[d]=word(imm)
            elif op==0x18:
                check(code[pc][:3]==(0,0,0),'bad immediate')
                regs[d]=word((imm & 0xffffffff)+(code[pc][3]<<32))
                pc+=1
            elif base in alu:
                rhs=regs[s] if op&8 else word(imm)
                if alu[base] in ('/','%'):guard=z.And(guard,rhs!=0)
                regs[d]=math[alu[base]](regs[d],rhs)
            else:raise ValueError('unsupported branch opcode '+hex(op))

def validate(p,binary):
    check(binary==elf(binary[120:]) and len(binary)%8==0,'unsupported ELF')
    code=list(struct.iter_unpack('<BBhi',binary[120:]))
    a,=p.accounts.values()
    check(a.flags<= {'mut','owned','signer'} and not p.functions and not p.pdas,'unsupported layout')
    start=10352+((a.size+7)&~7)
    mem={(1,0,8):word(1),(1,88,8):word(a.size),(1,start-8,8):word(p.input_size)}
    for offset,flag in [(9,'signer'),(10,'mut')]:
        mem[1,offset,1]=word(1) if flag in a.flags else z.ZeroExt(63,z.BitVec(flag,1))
    for i in range(4):
        k=z.BitVec('program.'+str(i),64)
        mem[1,start+p.input_size+8*i,8]=k
        mem[1,48+8*i,8]=k if 'owned' in a.flags else z.BitVec('owner.'+str(i),64)
    env,widths,fields={},{},{}
    for label,layout,bias in [('',p.inputs,start),(a.name+'.',a.fields,8)]:
        for name,(off,kind) in layout.items():
            check(kind in ('u8','u64'),'unsupported field')
            key=label+name
            w=widths[key]=SIZES[kind]
            loc=(1,bias+off,w)
            env[key]=mem[loc]=z.ZeroExt(64-w*8,z.BitVec('data.'+key,w*8))
            if label:fields[loc]=key
    paths=reference(p,env,widths)
    actual=list(execute(code,mem,fields))
    accepted=z.Or(*(g for _,g in paths))
    success=z.Or(*(g for _,g in actual))
    mismatch=[accepted!=success]
    for state,guard in actual:
        if z.is_false(z.simplify(guard)):continue
        for values,cond in paths:
            diff=z.Or(*(state[loc]!=values[key] for loc,key in fields.items()))
            mismatch.append(z.And(guard,cond,diff))
    solver=z.Solver()
    solver.set(timeout=30000)
    solver.add(z.simplify(z.Or(*mismatch)))
    result=solver.check()
    check(result==z.unsat,'branch equivalence '+('counterexample' if result==z.sat else 'inconclusive'))
    return dict(status='proved',ir_paths=len(paths),machine_paths=len(actual),
                solver_queries=1,elf_sha256=hashlib.sha256(binary).hexdigest())
