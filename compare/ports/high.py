"""Generate TypeSOL and Lean-SVM clients of their native wide arithmetic."""
from generate import Path,sys,fields,args,statements
out=Path(sys.argv[1])
ts='''import {type Mut, type u64, require, mulDiv, mulDivCeil} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface ResultCell { '''+' '.join(k+':u64;' for k in fields)+''' }
function power(x:u64, n:u64):u64 {
    let y:u64=1000000000000000000n;
    let factor:u64=x;
    let exp:u64=n;
'''
for j in range(16):
    ts+='''    if(exp%2n===1n){y=mulDiv(y,factor,1000000000000000000n);}
    exp=exp/2n;
    if(exp>0n){factor=mulDiv(factor,factor,1000000000000000000n);}
'''
ts+='''    return y;
}
/** @discriminator 0x01 */
export function run(cell:Mut<ResultCell>, '''+','.join('v_'+x+':u64' for x in args)+'''):void {
'''+statements('ts')+'\n'+'\n'.join(f'  cell.{k}=res_{k};' for k in fields)+'\n}\n'
(out/'full.ts').write_text(ts)
lean='''import LeanSVM.CPI
import LeanSVM.Math
open LeanSVM LeanSVM.AccountView LeanSVM.Math
namespace Finance
@[inline] def need (b : Bool) : SolanaM Unit := SolanaM.require b 16
def strictRatio (a b d : UInt64) : SolanaM UInt64 := do
  checkedSub64 (← mulDiv64Ceil a b d) 1
def power (x n : UInt64) : SolanaM UInt64 := do
  let mut y : UInt64 := 1000000000000000000
  let mut factor := x
  let mut exp := n
'''
for j in range(16):
    lean+='''  if exp % 2 == 1 then
    y ← mulDiv64 y factor 1000000000000000000
  exp := exp / 2
  if exp > 0 then
    factor ← mulDiv64 factor factor 1000000000000000000
'''
lean+='''  return y
def run (input : Ptr) : SolanaM Unit := do
  need ((← loadU64 input 0) == 1)
  let (cell,ix,pid) ← Input.parse1 input
  need (← isWritable cell)
  need (← pubkeyEq (ownerPtr cell) pid)
  need ((← dataLen cell) == 48)
  need (ix.len == 80)
  let output := dataPtr cell
'''
lean+=''.join(f'  let v_{k} ← loadU64 ix.ptr {8*i}\n' for i,k in enumerate(args))
lean+=statements('lean')+'\n'+''.join(f'  storeU64 output {8*i} res_{k}\n' for i,k in enumerate(fields))
(out/'Finance.lean').write_text(lean.replace('namespace Finance','set_option maxRecDepth 16384\nset_option maxHeartbeats 8000000\nnamespace Finance'))
c=(Path(__file__).parent/'finance.h').read_text()
c+=''.join(f'  U v_{k}=words[{1300+i}];\n' for i,k in enumerate(args))
c+=statements('c')+'\n'+''.join(f'  words[{12+i}]=res_{k};\n' for i,k in enumerate(fields))
(out/'full.c').write_text(c+'  return 0;\n}\n')
