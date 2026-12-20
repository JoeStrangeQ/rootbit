import LeanSVM.CPI
open LeanSVM
open LeanSVM.AccountView
open LeanSVM.CPI
namespace Cases

@[inline] def need (b : Bool) : SolanaM Unit := SolanaM.require b 16

@[inline] def base (a s : AccountView) (ix : ByteSlice) (pid kind size seed len seeds : UInt64) : SolanaM Unit := do
  need (ix.len == 24)
  need (← isSigner a)
  need (← isWritable s)
  need ((← dataLen s) == size)
  need (← pubkeyEq (ownerPtr s) pid)
  let d := dataPtr s
  need ((← loadU64 d 0) == kind)
  need (← pubkeyEq (d + 8) (keyPtr a))
  let literal ← stackAlloc 8
  storeU64 literal 0 seed
  storeU64 seeds 0 literal
  storeU64 seeds 8 len
  storeU64 seeds 16 (keyPtr a)
  storeU64 seeds 24 32
  let p ← stackAlloc 40
  let rc ← tryFindProgramAddress seeds 2 pid p (p + 32)
  need (rc == 0)
  need (← pubkeyEq (keyPtr s) p)
  storeU64 seeds 32 (p + 32)
  storeU64 seeds 40 1

def counter (input : Ptr) : SolanaM Unit := do
  need ((← loadU64 input 0) == 2)
  let (a,s,ix,pid) ← Input.parseStrict2 input
  let seeds ← stackAlloc 48
  base a s ix pid 42 48 32199698088816483 7 seeds
  let n ← loadU64 ix.ptr 8
  need (n != 0)
  need ((← loadU64 ix.ptr 0) == 1)
  let x ← loadU64 (dataPtr s) 40
  need (x + n >= x)
  storeU64 (dataPtr s) 40 (x + n)

@[inline] def transfer (t src dst auth : AccountView) (n seeds count : UInt64) : SolanaM Unit := do
  let buf ← stackAlloc 272
  let m := buf + 40
  let infos := buf + 88
  let payload := buf + 256
  storeU8 payload 0 3
  storeU64 payload 1 n
  writeMeta m src 1 0
  writeMeta (m+16) dst 1 0
  writeMeta (m+32) auth 0 1
  writeAccountInfo infos src
  writeAccountInfo (infos+56) dst
  writeAccountInfo (infos+112) auth
  writeInstruction buf (keyPtr t) m 3 payload 9
  let rc ← sysInvokeSignedC buf infos 3 seeds count
  SolanaM.require (rc == 0) rc

@[inline] def checkTok (t acc : AccountView) : SolanaM Unit := do
  need (← isWritable acc)
  need (← pubkeyEq (ownerPtr acc) (keyPtr t))
  need ((← dataLen acc) == 165)
  need ((← loadU8 (dataPtr acc) 108) == 1)

@[inline] def market (input : Ptr) (mode : UInt64) : SolanaM Unit := do
  need ((← loadU64 input 0) == 7)
  let (a,s,c,e,d,f,t,ix,pid) ← Input.parseStrict7 input
  let seeds ← stackAlloc 48
  base a s ix pid 43 112 500035838326 5 seeds
  checkTokenProg t
  checkTok t c
  checkTok t e
  checkTok t d
  checkTok t f
  let state := dataPtr s
  need (← pubkeyEq (state+48) (keyPtr c))
  need (← pubkeyEq (state+80) (keyPtr d))
  need (← pubkeyEq (dataPtr c+32) (keyPtr s))
  need (← pubkeyEq (dataPtr d+32) (keyPtr s))
  need (← pubkeyEq (dataPtr e+32) (keyPtr a))
  need (← pubkeyEq (dataPtr f+32) (keyPtr a))
  need (← pubkeyEq (dataPtr c) (dataPtr e))
  need (← pubkeyEq (dataPtr d) (dataPtr f))
  need (!(← pubkeyEq (dataPtr c) (dataPtr d)))
  need ((← loadU64 ix.ptr 0) == 1)
  let n ← loadU64 ix.ptr 8
  let lim ← loadU64 ix.ptr 16
  let x ← loadU64 (dataPtr c) 64
  let y ← loadU64 (dataPtr d) 64
  let v ← loadU64 state 40
  need (n != 0 && n <= 1000000)
  need (x != 0 && x <= 1000000)
  need (y != 0 && y <= 1000000)
  need (v != 0 && v <= 1000000)
  if mode == 3 then need (n <= v)
  if mode == 4 then need (n % 10 == 0 && n / 10 <= v)
  let q := if mode == 1 then y*(n*997)/(x*1000+n*997) else if mode == 2 then n*v/x else if mode == 3 then n*y/v else n/10
  let next := if mode == 1 then v+n*3/1000 else if mode == 2 then v+q else if mode == 3 then v-n else v-q
  need (q != 0 && q >= lim && q <= y)
  let bal ← loadU64 (dataPtr f) 64
  need (bal+q >= q)
  storeU64 state 40 next
  transfer t e c a n 0 0
  let signer ← stackAlloc 16
  storeU64 signer 0 seeds
  storeU64 signer 8 3
  transfer t d f s q signer 1

def swap (p : Ptr) : SolanaM Unit := market p 1
def stake (p : Ptr) : SolanaM Unit := market p 2
def repay (p : Ptr) : SolanaM Unit := market p 3
def fill (p : Ptr) : SolanaM Unit := market p 4
end Cases
