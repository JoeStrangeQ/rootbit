"""Render the same bounded ledger transitions for seven toolchains, plus Rootbit."""
from pathlib import Path
import re
# Each row is (guards, intermediate expressions, outputs). All operands u64.
PROGRAMS={
'amm':[
 ('a>0 b>0 y>0','q=x*9970;w=b*q/(a*10000+q);?w>=y','a+x b-w c+x*30/10000 d'),
 ('a>0 b>0 y>0','q=x*9970;w=a*q/(b*10000+q);?w>=y','a-w b+x c d+x*30/10000')],
'staking':[
 ('z>=c','w=a*(z-c)/1000','a+x b+w z d'),
 ('z>=c a>=x','w=a*(z-c)/1000','a-x b+w z d'),
 ('z>=c','w=b+a*(z-c)/1000;?w>=x;?d>=x','a w-x z d-x')],
'lending':[
 ('b>=x','', 'a+x b-x c d'),
 ('d>=x','q=c+x;?q*2<=a','a b q d-x'),
 ('c>=x','','a b c-x d+x'),
 ('a>=x','w=a-x;?w>=c*2','w b+x c d')],
'book':[
 ('y>0 b==0 d==0','','y x c d'),
 ('b>0 y>a d==0','','a b y x'),
 ('y>=a b>x','','a b-x c d'),
 ('y>=a b==x','','c d 0 0'),
 ('d==x c==y','','a b 0 0')]}
def emit(name,lang):
    rows=PROGRAMS[name]
    out=[]
    def expr(s):
        if lang=='ts':s=re.sub(r'\b[0-9]+\b',lambda m:m[0]+'n',s).replace('==','===')
        if lang=='c':s=re.sub(r'\b[0-9]+\b',lambda m:m[0]+'ULL',s)
        return s
    def check(s):
        s=expr(s)
        out.append(dict(ts=f'require({s},"guard");',rs=f'if !({s}){{return None;}}',c=f'if(!({s}))return 4;',lean=f'need ({s})',root=f'require {s}')[lang])
    for g in ['x>0','op<'+str(len(rows))]+[t+'<=1000000' for t in 'xyzabcd']:check(g)
    for i,(guards,steps,outputs) in enumerate(rows):
        if i:
            if lang=='root':out.append('else')
            elif lang in ('rs','c','ts'):out.append('}')
        if lang=='root':
            if i<len(rows)-1:out.append(f'if op == {i}')
        elif lang=='lean':out.append(('else ' if i else '')+(f'if op == {i} then' if i<len(rows)-1 else ''))
        else:out.append(('else ' if i else '')+(f'if ({expr("op=="+str(i))})' if i<len(rows)-1 else '')+'{')
        pos=len(out)
        for g in guards.split():check(g)
        for step in filter(None,steps.split(';')):
            if step.startswith('?'):check(step[1:]);continue
            k,v=step.split('=')
            out.append(dict(lean=f'let {k} := {v}',rs=f'let {k}={v};',c=f'uint64_t {k}={expr(v)};',ts=f'const {k}={expr(v)};',root=f'let {k} = {v}')[lang])
        vals=outputs.split()
        if lang=='rs':out.append('Some(['+','.join(vals)+'])')
        else:
            for j,(k,v) in enumerate(zip('abcd',vals)):
                if k==v:continue
                out.append(dict(ts=f'cell.{k}={expr(v)};',c=f'store(p+{104+j*8},{expr(v)});',lean=f'storeU64 ptr {8+j*8} ({v})',root=f'cell.{k} = {v}')[lang])
        if lang=='lean':out[pos:]=['  '+s for s in out[pos:]]
    if lang=='root':out.extend(['end']*(len(rows)-1)+['accept'])
    elif lang!='lean':out.append('}')
    return ('\n  ' if lang=='lean' else '\n').join(out)
lean='''import LeanSVM.CPI
open LeanSVM LeanSVM.AccountView
namespace Kernels
@[inline] def need (b : Bool) : SolanaM Unit := SolanaM.require b 16
'''
for name in PROGRAMS:
    folder=Path('src')/name
    folder.mkdir(exist_ok=True)
    lean+=f'''
def {name} (input : Ptr) : SolanaM Unit := do
  need ((← loadU64 input 0) == 1)
  let (cell,ix,pid) ← Input.parse1 input
  need (← isSigner cell)
  need (← isWritable cell)
  need (← pubkeyEq (ownerPtr cell) pid)
  need ((← dataLen cell) == 40)
  need (ix.len == 33)
  let ptr := dataPtr cell
  need ((← loadU64 ptr 0) == 42)
  need ((← loadU8 ix.ptr 0) == 1)
  let op ← loadU64 ix.ptr 1
  let x ← loadU64 ix.ptr 9
  let y ← loadU64 ix.ptr 17
  let z ← loadU64 ix.ptr 25
  let a ← loadU64 ptr 8
  let b ← loadU64 ptr 16
  let c ← loadU64 ptr 24
  let d ← loadU64 ptr 32
  {emit(name,'lean')}
'''
    (folder/'math.rs').write_text('''#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,[a,b,c,d]:[u64;4])->Option<[u64;4]>{
'''+emit(name,'rs')+'\n}\n')
    (folder/'program.root').write_text('''program market
input tag:u8 op:u64 x:u64 y:u64 z:u64
account cell signer mut owned kind:u64 a:u64 b:u64 c:u64 d:u64
require cell.kind == 42
require tag == 1
let a = cell.a
let b = cell.b
let c = cell.c
let d = cell.d
'''+emit(name,'root')+'\n')
    (folder/'program.ts').write_text('''import {type Mut,type u64,require} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface Cell { a:u64; b:u64; c:u64; d:u64; }
/** @discriminator 0x01 */
export function run(cell:Mut<Cell>,op:u64,x:u64,y:u64,z:u64):void {
const a=cell.a;const b=cell.b;const c=cell.c;const d=cell.d;
'''+emit(name,'ts')+'\n}\n')
    (folder/'program.c').write_text('''#include <stdint.h>
static inline uint64_t load(uint8_t*p){uint64_t v;__builtin_memcpy(&v,p,8);return v;}
static inline void store(uint8_t*p,uint64_t v){__builtin_memcpy(p,&v,8);}
uint64_t entrypoint(uint8_t*p){
 if(load(p)!=1||!p[9]||!p[10]||load(p+88)!=40||load(p+96)!=42)return 1;
 uint8_t*ix=p+10392;
 if(load(ix-8)!=33||*ix!=1)return 2;
 for(int i=0;i<32;i+=8)if(load(p+48+i)!=load(ix+33+i))return 3;
 uint64_t op=load(ix+1),x=load(ix+9),y=load(ix+17),z=load(ix+25);
 uint64_t a=load(p+104),b=load(p+112),c=load(p+120),d=load(p+128);
'''+emit(name,'c')+'\nreturn 0;\n}\n')
Path('src/Kernels.lean').write_text(lean+'end Kernels\n')
driver=Path('../suite/src/EmitK.lean').read_text()
Path('src/EmitK.lean').write_text(re.sub(r'\[`Kernels.arithmetic.*?\]', '['+', '.join('`Kernels.'+s for s in PROGRAMS)+']',driver))
