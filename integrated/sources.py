from pathlib import Path
import re,sys
sys.path.insert(0,'..')
from rb import ir
from rb.compiler import compile_program
Path("bin/rootbit").mkdir(parents=True,exist_ok=True)
root="""input tag:u64 n:u64 minimum:u64
account a signer
account s mut owned kind:u64 authority:pubkey value:u64 custody:pubkey recipient:pubkey
account c mut token
account e mut token
account d mut token
account f mut token
callee spl "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
pda s = ["vault", a.key]
require tag == 1
require s.kind == 43
require s.authority == a.key
require s.custody == c.key
require s.recipient == d.key
require c.authority == s.key
require d.authority == s.key
require e.authority == a.key
require f.authority == a.key
require c.mint == e.mint
require d.mint == f.mint
require c.mint != d.mint
let v = s.value
let x = c.balance
let y = d.balance
"""
ts=Path('../bench/extended/vault.ts').read_text().split('export function')[0]+'''export function trade(a:Signer,s:Mut<State>,c:Mut<TokenAccount>,e:Mut<TokenAccount>,d:Mut<TokenAccount>,f:Mut<TokenAccount>,spl:TokenProgram,n:u64,minimum:u64):void {
  const bump=findProgramAddressBump(["vault",a.key],programId());
  requirePda(s,["vault",a.key],bump);
  require(s.authority===a.key && s.custody===c.key && s.recipient===d.key,"keys");
  require(c.owner===s.key && d.owner===s.key && e.owner===a.key && f.owner===a.key,"owner");
  require(c.mint===e.mint && d.mint===f.mint && c.mint!==d.mint,"mint");
  require(!c.isFrozen && !e.isFrozen && !d.isFrozen && !f.isFrozen,"frozen");
  const x=c.amount;
  const y=d.amount;
  const v=s.value;
'''
for k in 'nvxy':
 root+=f'require {k} > 0\nrequire {k} <= 1000000\n'
 ts+=f'  require({k}>0n && {k}<=1000000n,"range");\n'
for name,pre,q,nxt in [('swap',[],'y*(n*997)/(x*1000+n*997)','v+n*3/1000'),('stake',[],'n*v/x','v+q'),('repay',['n<=v'],'n*y/v','v-n'),('fill',['n%10==0','n/10<=v'],'n/10','v-q')]:
 code=f'program {name}\n'+root+''.join('require '+t+'\n' for t in pre)+f'''let q = {q}
require q > 0
require q >= minimum
require q <= y
require f.balance + q >= q
s.value = {nxt}
invoke(spl, [write(e),write(c),sign(a)], [u8(3),u64(n)])
invoke(spl, [write(d),write(f),sign(s)], [u8(3),u64(q)])
accept
'''
 Path(name+'.root').write_text(code)
 Path('bin/rootbit/'+name+'.so').write_bytes(compile_program(ir.encode(code))[0])
 def big(x):return re.sub(r'\d+',lambda m:m[0]+'n',x).replace('==','===')
 Path(name+'.ts').write_text(ts+''.join(f'  require({big(t)},"bounds");\n' for t in pre)+f'''  const q={big(q)};
  require(q>0n && q>=minimum && q<=y && f.amount+q>=q,"quote");
  s.value={big(nxt)};
  spl.transfer(e,c,a,n);
  spl.transfer(d,f,s,q,["vault",a.key,bump]);
}}
''')
