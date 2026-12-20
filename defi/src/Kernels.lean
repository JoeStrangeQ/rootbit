import LeanSVM.CPI
open LeanSVM LeanSVM.AccountView
namespace Kernels
@[inline] def need (b : Bool) : SolanaM Unit := SolanaM.require b 16

def amm (input : Ptr) : SolanaM Unit := do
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
  need (x>0)
  need (op<2)
  need (x<=1000000)
  need (y<=1000000)
  need (z<=1000000)
  need (a<=1000000)
  need (b<=1000000)
  need (c<=1000000)
  need (d<=1000000)
  if op == 0 then
    need (a>0)
    need (b>0)
    need (y>0)
    let q := x*9970
    let w := b*q/(a*10000+q)
    need (w>=y)
    storeU64 ptr 8 (a+x)
    storeU64 ptr 16 (b-w)
    storeU64 ptr 24 (c+x*30/10000)
  else 
    need (a>0)
    need (b>0)
    need (y>0)
    let q := x*9970
    let w := a*q/(b*10000+q)
    need (w>=y)
    storeU64 ptr 8 (a-w)
    storeU64 ptr 16 (b+x)
    storeU64 ptr 32 (d+x*30/10000)

def staking (input : Ptr) : SolanaM Unit := do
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
  need (x>0)
  need (op<3)
  need (x<=1000000)
  need (y<=1000000)
  need (z<=1000000)
  need (a<=1000000)
  need (b<=1000000)
  need (c<=1000000)
  need (d<=1000000)
  if op == 0 then
    need (z>=c)
    let w := a*(z-c)/1000
    storeU64 ptr 8 (a+x)
    storeU64 ptr 16 (b+w)
    storeU64 ptr 24 (z)
  else if op == 1 then
    need (z>=c)
    need (a>=x)
    let w := a*(z-c)/1000
    storeU64 ptr 8 (a-x)
    storeU64 ptr 16 (b+w)
    storeU64 ptr 24 (z)
  else 
    need (z>=c)
    let w := b+a*(z-c)/1000
    need (w>=x)
    need (d>=x)
    storeU64 ptr 16 (w-x)
    storeU64 ptr 24 (z)
    storeU64 ptr 32 (d-x)

def lending (input : Ptr) : SolanaM Unit := do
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
  need (x>0)
  need (op<4)
  need (x<=1000000)
  need (y<=1000000)
  need (z<=1000000)
  need (a<=1000000)
  need (b<=1000000)
  need (c<=1000000)
  need (d<=1000000)
  if op == 0 then
    need (b>=x)
    storeU64 ptr 8 (a+x)
    storeU64 ptr 16 (b-x)
  else if op == 1 then
    need (d>=x)
    let q := c+x
    need (q*2<=a)
    storeU64 ptr 24 (q)
    storeU64 ptr 32 (d-x)
  else if op == 2 then
    need (c>=x)
    storeU64 ptr 24 (c-x)
    storeU64 ptr 32 (d+x)
  else 
    need (a>=x)
    let w := a-x
    need (w>=c*2)
    storeU64 ptr 8 (w)
    storeU64 ptr 16 (b+x)

def book (input : Ptr) : SolanaM Unit := do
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
  need (x>0)
  need (op<5)
  need (x<=1000000)
  need (y<=1000000)
  need (z<=1000000)
  need (a<=1000000)
  need (b<=1000000)
  need (c<=1000000)
  need (d<=1000000)
  if op == 0 then
    need (y>0)
    need (b==0)
    need (d==0)
    storeU64 ptr 8 (y)
    storeU64 ptr 16 (x)
  else if op == 1 then
    need (b>0)
    need (y>a)
    need (d==0)
    storeU64 ptr 24 (y)
    storeU64 ptr 32 (x)
  else if op == 2 then
    need (y>=a)
    need (b>x)
    storeU64 ptr 16 (b-x)
  else if op == 3 then
    need (y>=a)
    need (b==x)
    storeU64 ptr 8 (c)
    storeU64 ptr 16 (d)
    storeU64 ptr 24 (0)
    storeU64 ptr 32 (0)
  else 
    need (d==x)
    need (c==y)
    storeU64 ptr 24 (0)
    storeU64 ptr 32 (0)
end Kernels
