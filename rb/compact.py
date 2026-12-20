"""Coalesce a dying source into its destination's register lifetime."""
import re
from .sbpf import JUMPS, LOAD, STORE


def reuse(c,live,frozen,erase):
    code=c.insns
    labels=set(c.labels.values())
    touched=set()
    for i,(op,d,s,*_) in enumerate(code):
        if op!=191 or i in touched or i in frozen or i in erase or s in (1,10) or d in (1,10) or s in live[i+1]:continue
        # Restrict rewrites to single-entry chains with no competing use
        # of the original register. A failure edge exits with a constant.
        for j in range(i+1,len(code)):
            if j in labels or j in frozen or j in erase or j in touched:break
            k,a,b,o,v,t=code[j]
            if k in (5,133,149) or k in LOAD.values() or k==24:break
            if k&~8 in JUMPS.values() and o not in c.failures.values():break
            if k not in STORE.values() and k&7!=7 and k&~8 not in JUMPS.values():break
            if a==s or (k in STORE.values() or k&8) and b==s:break
            if d in live[j+1]:continue
            for h in range(i+1,j+1):
                k,a,b,o,v,t=code[h]
                code[h]=(k,s if a==d else a,s if b==d else b,o,v,
                         re.sub(r'\br'+str(d)+r'\b','r'+str(s),t))
                touched.add(h)
            erase.add(i)
            break
