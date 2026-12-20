import LeanSVM.CPI
open LeanSVM LeanSVM.AccountView
namespace Kernels
@[inline] def need (b : Bool) : SolanaM Unit := SolanaM.require b 16

def arithmetic (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 ((x + y))
  else if op == 1 then
    storeU64 d 8 ((x * y))
  else if op == 2 then
    storeU64 d 8 ((x / y))
  else
    storeU64 d 8 ((x % y))

def flags (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 ((x &&& y))
  else if op == 1 then
    storeU64 d 8 ((x ||| y))
  else if op == 2 then
    storeU64 d 8 ((x ^^^ y))
  else
    storeU64 d 8 (((x &&& z) ||| (y &&& (65535 ^^^ z))))

def order (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 (if (x < y) then x else y)
  else if op == 1 then
    storeU64 d 8 (if (x > y) then x else y)
  else if op == 2 then
    storeU64 d 8 (if (x >= y) then (x - y) else (y - x))
  else
    storeU64 d 8 (if ((x + y) < z) then (x + y) else z)

def pricing (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 (((x * y) / (z + x)))
  else if op == 1 then
    storeU64 d 8 (((x * y) / 10000))
  else if op == 2 then
    storeU64 d 8 (((((x * 10000) + y) - 1) / y))
  else
    storeU64 d 8 (((x * 10000) / (x + y)))

def ledger (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 ((v + x))
  else if op == 1 then
    storeU64 d 8 (if (v >= x) then (v - x) else 0)
  else if op == 2 then
    storeU64 d 8 ((v + ((v * y) / 10000)))
  else
    storeU64 d 8 ((v ^^^ ((v ^^^ x) &&& y)))

def allocation (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 (((x * y) / z))
  else if op == 1 then
    storeU64 d 8 (((((x * y) + z) - 1) / z))
  else if op == 2 then
    storeU64 d 8 (if (y >= z) then x else ((x * y) / z))
  else
    storeU64 d 8 ((x - ((x / y) * y)))

def statistics (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 ((((x + y) + z) / 3))
  else if op == 1 then
    storeU64 d 8 ((((x * y) + (v * z)) / (y + z)))
  else if op == 2 then
    storeU64 d 8 ((((x * x) + (y * y)) + (z * z)))
  else
    storeU64 d 8 ((((v * 3) + x) / 4))

def risk (input : Ptr) : SolanaM Unit := do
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
    storeU64 d 8 (((x * 10000) / (y + z)))
  else if op == 1 then
    storeU64 d 8 (if ((x * y) >= (z * 10000)) then 1 else 0)
  else if op == 2 then
    storeU64 d 8 (if ((x + y) > v) then ((x + y) - v) else 0)
  else
    storeU64 d 8 (((x * (10000 - y)) / 10000))
end Kernels
