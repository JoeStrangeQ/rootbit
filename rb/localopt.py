"""Forward value numbering and backward liveness for fixed ABI arithmetic calls."""
from .sbpf import ALU,LOAD,STORE,JUMPS
from .schedule import compact


def optimize(c):
    if not c.fixed or c.repeat_bounds:return
    code=c.insns
    for pc,(op,d,s,off,imm,text) in enumerate(code):
        if op==0x85 and (s!=1 or text not in ('local power','local ratio')):return
        if op in STORE.values() and (d not in (1,10) or d==10 and (off%8 or op!=STORE[8])):return
        if op in LOAD.values() and (s not in (1,10) or s==10 and (off%8 or op!=LOAD[8])):return
        if isinstance(off,str) and c.labels.get(off,len(code))<=pc:return
    # Values are specific to a basic block. Account writes invalidate all
    # account reads. Local calls preserve the caller's stack and r6..r9.
    targets=set(c.labels.values())|{0}
    skip=set()
    for i,(op,d,s,off,k,text) in enumerate(code):
        if i in targets:
            regs=[object() for _ in range(11)]
            slots={}
            memory={}
        def source(v,default):
            return next((j for j in (6,7,8,9,0,4,5,2,3) if regs[j]==v),default)
        if op==0x85:
            regs[:6]=[object() for _ in range(6)]
        elif op in (0xbf,0xb7,0x18) or op in LOAD.values():
            if op==0xbf:v=regs[s]
            elif op==0xb7:v=('imm',k)
            elif op==0x18:v=('wide',k,code[i+1][4])
            elif s==10:v=slots.setdefault(off,object())
            else:v=memory.setdefault((off,op),object())
            prev=source(v,None)
            if regs[d]==v:
                skip.add(i)
                if op==0x18:skip.add(i+1)
            elif prev is not None and d!=1:
                code[i]=(0xbf,d,prev,0,0,f'mov r{d}, r{prev}')
                if op==0x18:skip.add(i+1)
            regs[d]=v
        elif op in STORE.values():
            if d==10:slots[off]=regs[s]
            else:memory.clear()
            r=source(regs[s],s)
            if r!=s:code[i]=(op,d,r,off,k,text.rsplit('r',1)[0]+f'r{r}')
        elif op&~8 in JUMPS.values():
            r=source(regs[d],d)
            t=source(regs[s],s) if op&8 else s
            if (r,t)!=(d,s):
                name=next(key for key,val in JUMPS.items() if val==op&~8)
                rhs=f'r{t}' if op&8 else k
                code[i]=(op,r,t,off,k,f'if r{r} {name} {rhs} goto {off}')
        elif op&~8 in ALU.values():
            if op&8:
                r=source(regs[s],s)
                if r!=s:code[i]=(op,d,r,off,k,text.rsplit('r',1)[0]+f'r{r}')
            regs[d]=object()
        elif op==5:targets.add(i+1)
        elif op!=0:raise ValueError('unexpected fixed helper opcode')
    compact(c,skip)
    # The success epilogue writes r0. Failure targets also return constants.
    live=[set() for _ in range(len(c.insns)+1)]
    skip=set()
    for i in reversed(range(len(c.insns))):
        op,d,s,off,k,text=c.insns[i]
        after=live[i+1].copy() if op!=5 else set()
        if isinstance(off,str) and off in c.labels:after.update(live[c.labels[off]])
        live[i]=after
        if op==0x85:
            after.difference_update(range(6))
            after.update((2,3) if text=='local power' else (2,3,4,5))
        elif op in STORE.values():
            if d==10:
                if off not in after:
                    skip.add(i)
                    continue
                after.remove(off)
            after.update((d,s))
        elif op&~8 in JUMPS.values():
            after.add(d)
            if op&8:after.add(s)
        elif op not in (0,5):
            if d not in after and op&~8 not in (ALU['/'],ALU['%']):
                skip.add(i)
                if op==0x18:skip.add(i+1)
                continue
            after.discard(d)
            if op in LOAD.values():
                after.add(s)
                if s==10:after.add(off)
            elif op==0xbf:after.add(s)
            elif op&~8 in ALU.values():
                after.add(d)
                if op&8:after.add(s)
    compact(c,skip)
    terminal_subtractions(c)


def terminal_subtractions(c):
    """Consume a dead pinned register directly in a checked subtraction chain."""
    import re
    code=c.insns
    labels=set(c.labels.values())
    skip=set()
    for i,(op,tmp,src,*_) in enumerate(code):
        if op!=0xbf or tmp!=2 or src not in range(4,10):
            continue
        changes={}
        dirty=False
        for j in range(i+1,len(code)):
            op,d,s,off,k,text=code[j]
            if j in labels:
                break
            if op==5:
                if dirty and c.labels.get(off)==len(code):
                    skip.add(i)
                    for pc,row in changes.items():
                        code[pc]=row
                break
            if op==0xad and off=='error_1' and s not in (tmp,src):
                if d==src and dirty:
                    break
            elif op==0x1f and d==tmp and s not in (src,tmp):
                dirty=True
            elif op==LOAD[8] and d==3 and s==1:
                continue
            elif op==STORE[8] and d==1 and s==tmp:
                changes[j]=(op,d,src,off,k,text.replace('r2',f'r{src}'))
                continue
            elif op==0xbf and d==tmp and s not in (src,tmp):
                # The temporary is overwritten. The source must remain dead
                # on the remainder of this straight-line success path.
                for q in range(j,len(code)):
                    a,b,t,target,_,_=code[q]
                    if q in labels or src in (b,t):
                        break
                    if a==5 and c.labels.get(target)==len(code) and dirty:
                        skip.add(i)
                        for pc,row in changes.items():
                            code[pc]=row
                        break
                    if a not in (0xbf,0x1f,LOAD[8],STORE[8]) and not (a==0xad and target=='error_1'):
                        break
                break
            else:
                break
            if d==tmp:
                changes[j]=(op,src,s,off,k,re.sub(r'\br2\b',f'r{src}',text))
    compact(c,skip)


def shorten_dispatch(c):
    """Skip the first half of a chain of increasing unsigned equality tests.

    The skip edge follows only consecutive taken branches that read the
    same register with no intervening instructions or register writes.
    """
    code=c.insns
    taken=set()
    candidates=[]
    for pc,(op,d,_,_,_,_) in enumerate(code):
        if op!=JUMPS['!='] or pc in taken:
            continue
        chain=[]
        pos=pc
        while pos<len(code):
            ins,r,_,target,value,_=code[pos]
            if (ins!=op or r!=d or value<0 or target not in c.labels or
                    c.labels[target]<=pos or (chain and value<=chain[-1][1])):
                break
            chain.append((pos,value,target))
            taken.add(pos)
            pos=c.labels[target]
        if len(chain)>=5:
            pivot=chain[len(chain)//2-1]
            candidates.append((pc,d,pivot[1],pivot[2]))
    for pc,r,limit,label in reversed(candidates):
        code.insert(pc,(JUMPS['>'],r,0,label,limit,f'if r{r} > {limit} goto {label}'))
        c.labels={k:i+(i>pc) for k,i in c.labels.items()}
        c.sections=[(k,i+(i>pc)) for k,i in c.sections]


def reuse_zero(c):
    """Sink independent constant stores into the return-zero epilogue."""
    code=c.insns
    labels=set(c.labels.values())
    skip=set()
    for i,ins in enumerate(code):
        if ins[:5]!=(0xb7,2,0,0,0):
            continue
        j=i+1
        while j<len(code) and code[j][:3]==(STORE[8],1,2) and j not in labels:
            j+=1
        if j==i+1:
            continue
        offsets={row[3] for row in code[i+1:j]}
        for k in range(j,len(code)-1):
            op,d,s,off,imm,_=code[k]
            if k in labels or 2 in (d,s):
                break
            if code[k][:5]==(0xb7,0,0,0,0) and code[k+1][0]==0x95:
                stores=[(STORE[8],1,0,n,0,f'st64 [r1+{n}], r0') for _,_,_,n,_,_ in code[i+1:j]]
                code[i:k+1]=[ins]+code[j:k+1]+stores
                skip.add(i)
                break
            if op==0xad and off=='error_1':
                continue
            if op==0x1f and d not in (1,10):
                continue
            if op in (LOAD[8],STORE[8]) and (s if op==LOAD[8] else d)==1:
                if op==LOAD[8] and d==1:break
                if all(abs(off-x)>=8 for x in offsets):continue
            break
    if skip:compact(c,skip)
