from pathlib import Path
import json,sys
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
from rb import ir
from rb.language import Program
from rb.compiler import Compiler

common="""invariant c.balance + e.balance == old(c.balance) + old(e.balance)
invariant d.balance + f.balance == old(d.balance) + old(f.balance)
ensures c.balance == old(c.balance) + n
ensures f.balance >= old(f.balance) + minimum
ensures signed(a) == 1
ensures derived(s) == 1
ensures calls() == 2
ensures s.authority == a.key
ensures c.authority == s.key
ensures d.authority == s.key
"""
extra={
'swap':"""invariant c.balance * d.balance >= old(c.balance) * old(d.balance)
ensures s.value == old(s.value) + n * 3 / 1000
""",
'stake':"""ensures s.value == old(s.value) + f.balance - old(f.balance)
invariant (s.value - old(s.value)) * old(c.balance) <= n * old(s.value)
""",
'repay':"""ensures s.value + n == old(s.value)
invariant d.balance * old(s.value) >= s.value * old(d.balance)
""",
'fill':"""ensures (old(s.value) - s.value) * 10 == n
invariant s.value + f.balance == old(s.value) + old(f.balance)
"""}
if __name__=='__main__':
    for name,clauses in extra.items():
        src=(base/'integrated'/(name+'.root')).read_text()
        text=src.replace('require tag',common+clauses+'require tag')
        for line in text.splitlines():
            if line.startswith(('let q = ','s.value = ')):
                expr=line.split(' = ',1)[1]
                text=text.replace(line,'prove safe('+expr+') == 1\n'+line)
        path=base/'verified'/(name+'.root')
        path.write_text(text)
        c=Compiler(Program(ir.encode(text)))
        elf,_=c.build()
        assert elf==Compiler(Program(ir.encode(src))).build()[0]
        path.with_suffix('.json').write_text(json.dumps(c.verification,indent=2)+'\n')
        path.with_suffix('.so').write_bytes(elf)
        print(name,len(c.verification['properties']),len(elf),flush=True)
