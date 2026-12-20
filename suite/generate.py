import ast
from pathlib import Path
from workloads import GROUPS

OPS={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Div:"/",ast.Mod:"%",ast.BitAnd:"&",ast.BitOr:"|",ast.BitXor:"^",ast.Lt:"<",ast.Gt:">",ast.GtE:">="}
def draw(t,lang):
    f=lambda q:draw(q,lang)
    if isinstance(t,ast.Name):return t.id
    if isinstance(t,ast.Constant):return str(t.value)+{"ts":"n","c":"ULL"}.get(lang,"")
    op=OPS[type(t.op if isinstance(t,ast.BinOp) else t.ops[0])]
    if lang=="lean":op={"&":"&&&","|":"|||","^":"^^^"}.get(op,op)
    return "("+f(t.left)+" "+op+" "+f(t.right if isinstance(t,ast.BinOp) else t.comparators[0])+")"
def render(expr,lang):
    t=ast.parse(expr,mode="eval").body
    if not isinstance(t,ast.IfExp):return draw(t,lang)
    c,a,b=(draw(n,lang) for n in (t.test,t.body,t.orelse))
    if lang=="lean":return f"if {c} then {a} else {b}"
    if lang=="rs":return f"if {c} {{ {a} }} else {{ {b} }}"
    if lang=="root":return (c,a,b)
    return f"({c} ? {a} : {b})"

lean="""import LeanSVM.CPI
open LeanSVM LeanSVM.AccountView
namespace Kernels
@[inline] def need (b : Bool) : SolanaM Unit := SolanaM.require b 16
"""
for name, tasks in GROUPS.items():
    forms=[render(e,"lean") for _,e in tasks]
    lean+=f"""
def {name} (input : Ptr) : SolanaM Unit := do
  need ((← loadU64 input 0) == 1)
  let (a,ix,pid) ← Input.parse1 input
  need (← isWritable a)
  need (← pubkeyEq (ownerPtr a) pid)
  need ((← dataLen a) == 16)
  need (ix.len == 33)
  let d := dataPtr a
  need ((← loadU64 d 0) == 42)
  need ((← loadU8 ix.ptr 0) == 1)
  let op ← loadU64 ix.ptr 1
  let x ← loadU64 ix.ptr 9
  let y ← loadU64 ix.ptr 17
  let z ← loadU64 ix.ptr 25
  let v ← loadU64 d 8
  need (x > 0 && x <= 10000 && y > 0 && y <= 10000 && z > 0 && z <= 10000 && v <= 10000 && op < 4)
  if op == 0 then
    storeU64 d 8 ({forms[0]})
  else if op == 1 then
    storeU64 d 8 ({forms[1]})
  else if op == 2 then
    storeU64 d 8 ({forms[2]})
  else
    storeU64 d 8 ({forms[3]})
"""
Path('src/Kernels.lean').write_text(lean+"end Kernels\n")
driver=Path('../bench/lean/Emit.lean').read_text().replace('`Cases }','`Kernels }').replace('`Cases.counter, `Cases.vault, `Cases.escrow',', '.join('`Kernels.'+s for s in GROUPS)).replace('drop 6','drop 8')
Path('src/EmitK.lean').write_text(driver)
for name,tasks in GROUPS.items():
    folder=Path("src")/name
    folder.mkdir(exist_ok=True)
    rs=[render(e,'rs') for _,e in tasks]
    (folder/'math.rs').write_text(f"""
#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,v:u64)->Option<u64>{{
    if x==0||x>10000||y==0||y>10000||z==0||z>10000||v>10000||op>=4{{return None}}
    Some(match op{{0=>{rs[0]},1=>{rs[1]},2=>{rs[2]},_=>{rs[3]}}})
}}
""")
    (folder/'program.root').write_text("""program kernel
input tag:u8 op:u64 x:u64 y:u64 z:u64
account cell mut owned kind:u64 value:u64
require cell.kind == 42
require tag == 1
require op < 4
require x > 0
require x <= 10000
require y > 0
require y <= 10000
require z > 0
require z <= 10000
require cell.value <= 10000
let v = cell.value
""" + ''.join(('if op == '+str(i)+'\n' if i<3 else '')+
    (f'if {expr[0]}\n    cell.value = {expr[1]}\nelse\n    cell.value = {expr[2]}\nend\n' if isinstance(expr,tuple) else 'cell.value = '+expr+'\n')+
    ('else\n' if i<3 else '') for i,expr in enumerate(render(e,"root") for _,e in tasks))+"end\nend\nend\naccept\n")
    ts=[render(e,"ts") for _,e in tasks]
    (folder/'program.ts').write_text('''import {type Mut, type u64, require} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface Cell { value: u64; }
/** @discriminator 0x01 */
export function run(cell: Mut<Cell>, op:u64, x:u64, y:u64, z:u64):void {
    const v = cell.value;
    require(op<4n && x>0n && x<=10000n && y>0n && y<=10000n && z>0n && z<=10000n && v<=10000n,"domain");
''' + ''.join('    '+('if' if i==0 else 'else if')+' (op === '+str(i)+'n) { cell.value = '+expr+'; }\n' for i,expr in enumerate(ts[:3]))+'    else { cell.value = '+ts[3]+'; }\n}\n')
    c=[render(e,"c") for _,e in tasks]
    (folder/'program.c').write_text('''#include <stdint.h>
static inline uint64_t load(uint8_t *p) {
    uint64_t v;
    __builtin_memcpy(&v,p,8);
    return v;
}
uint64_t entrypoint(uint8_t *p) {
    if(load(p)!=1 || p[10]!=1 || load(p+88)!=16 || load(p+96)!=42) return 1;
    uint8_t *ix=p+10368;
    if(load(ix-8)!=33 || *ix!=1) return 2;
    for(int i=0;i<32;i+=8) if(load(p+48+i)!=load(ix+33+i)) return 2;
    uint64_t op=load(ix+1), x=load(ix+9), y=load(ix+17), z=load(ix+25), v=load(p+104);
    if(op>=4 || x==0 || x>10000 || y==0 || y>10000 || z==0 || z>10000 || v>10000) return 3;
    uint64_t result;
    switch(op) {
''' + ''.join(f"        case {i}: result = {expr}; break;\n" for i,expr in enumerate(c)) + '''        default: return 4;
    }
    __builtin_memcpy(p+104,&result,8);
    return 0;
}
''')
