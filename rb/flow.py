"""Forward value numbering and backward register/frame liveness on the fixed ABI."""
from .sbpf import JUMPS, LOAD, STORE, Assembler, ALU

reverse={v:k for k,v in {**JUMPS,**ALU}.items()}


def optimize(c):
    for _ in range(3):
        sweep(c)


def sweep(c):
    code=c.insns
    if any((op in STORE.values() and d==10 or op in LOAD.values() and s==10)
           and (op not in (123,121) or off%8) for op,d,s,off,_,_ in code):
        return
    if any(op in (0x72,0x7a) or op==133 and txt not in ('local ratio','local power')
           and not txt.startswith('local L') for op,_,_,_,_,txt in code):
        return
    # Leave the paired leaf and its local helper intact for translation validation.
    frozen=set()
    for i,(op,d,s,o,k,t) in enumerate(code):
        if op==119 and k==42:
            frozen.update(range(i-1,i+149))
    successors=[]
    for i,(op,d,s,o,k,t) in enumerate(code):
        edges=[] if op in (5,149) else [i+1]
        if isinstance(o,str) and o not in c.failures.values():
            if o not in c.labels or c.labels[o]<=i:return
            edges.append(c.labels[o])
        successors.append(edges)
    if any(op==133 and i not in frozen and t not in ('local ratio','local power')
           for i,(op,d,s,o,k,t) in enumerate(code)):return
    # An intersection at each join keeps only values available on every incoming edge.
    incoming={0:{}}
    erase=set()
    for i,(op,d,s,o,k,t) in enumerate(code):
        state=incoming.pop(i,{})
        # Forward the defining register through move chains and stores.
        # Restrict to scalar temporaries so ABI pointer identity stays explicit.
        if i not in frozen and s in (2,3) and s in state and (op==191 or op==123):
            alias=next((r for r in (0,4,5,6,7,8,9) if state.get(r)==state[s]),None)
            if alias is not None and d!=alias:
                a=Assembler()
                if op==191:a.mov(d,alias)
                else:a.store(d,o,alias)
                code[i]=a.insns[0]
                s=alias
        if i in frozen:state={}
        elif op==133:
            state={key:v for key,v in state.items() if key<0 or key>=6}
            state[0]=("return",i)
        elif op==123 and d==10:
            if s in state and state.get(o)==state[s]:erase.add(i)
            state[o]=state.get(s,('unknown',i))
        elif op in LOAD.values() or op in (183,191):
            value=('def',i)
            if op==121 and s==10:value=state.get(o,value)
            elif op==191:value=state.get(s,value)
            elif op==183:value=('imm',k)
            if state.get(d)==value:erase.add(i)
            elif op==121 and s==10:
                a=Assembler()
                if value[0]=='imm':a.const(d,value[1])
                else:
                    src=next((r for r in range(10) if state.get(r)==value),None)
                    if src is not None:a.mov(d,src)
                if a.insns:code[i]=a.insns[0]
            if op==121 and s==10:
                state[o]=value
                # A staging slot often copies a live local. Read that local directly.
                if i not in erase and not a.insns:
                    original=next((slot for slot,v in state.items() if o<slot<0 and v==value),None)
                    if original is not None:
                        a.load(d,10,original)
                        code[i]=a.insns[0]
            state[d]=value
        elif op&~8 in JUMPS.values() or op&7==7:
            arg=state.get(s) if op&8 else ('imm',k)
            if arg and arg[0]=='imm' and 0<=arg[1]<1<<31:
                if op&8 and (op&~8 in JUMPS.values() or op&~8 in ALU.values()) and not (op in (63,159) and arg[1]==0):
                    a=Assembler()
                    if op&7==7:a.alu(reverse[op&~8],d,arg[1])
                    else:a.branch(reverse[op&~8],d,arg[1],o)
                    code[i]=a.insns[0]
                if op&~8 in JUMPS.values() and state.get(d,('?',))[0]=='imm':
                    x,y=state[d][1]%(1<<64),arg[1]
                    if not {21:x==y,85:x!=y,37:x>y,53:x>=y,165:x<y,181:x<=y}[op&~8]:
                        erase.add(i)
            if op&7==7:state[d]=('def',i)
        elif op==24:state[d]=('def',i)
        for j in successors[i]:
            if j in incoming:
                incoming[j]={r:v for r,v in state.items() if incoming[j].get(r)==v}
            else:incoming[j]=state.copy()
    live={len(code):set()}
    for i in reversed(range(len(code))):
        op,d,s,o,k,t=code[i]
        used=set().union(*(live[j] for j in successors[i]))
        live[i]=used
        if i in frozen:
            used.update(range(10))
            continue
        if i in erase or op in (0,5):continue
        if op==149:used.add(0)
        elif op==133:
            used.difference_update(range(6))
            used.update((2,3,4,5) if t=='local ratio' else (2,3))
        elif op in STORE.values():
            if d==10:
                if o not in used:
                    erase.add(i)
                    continue
                used.discard(o)
            used.update((d,s))
        elif op&~8 in JUMPS.values():
            used.add(d)
            if op&8:used.add(s)
        elif op in LOAD.values() or op in (183,191,24):
            if d not in used:
                erase.add(i)
                if op==24:erase.add(i+1)
                continue
            used.discard(d)
            if op in LOAD.values():used.add(o if s==10 else s)
            if op==191:used.add(s)
        elif op&7==7:
            used.add(d)
            if op&8:used.add(s)
        else:used.update(range(10))
    new=[]
    reloc=[]
    for i,row in enumerate(code):
        reloc.append(len(new))
        if i not in erase:new.append(row)
    reloc.append(len(new))
    c.insns=new
    c.labels={k:reloc[i] for k,i in c.labels.items()}
    c.sections=[(k,reloc[i]) for k,i in c.sections]
