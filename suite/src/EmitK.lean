import LeanSVM.Compiler.Driver
open Lean LeanSVM.Compiler
def main : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{ module := `Kernels }] {}
  for entry in [`Kernels.arithmetic, `Kernels.flags, `Kernels.order, `Kernels.pricing, `Kernels.ledger, `Kernels.allocation, `Kernels.statistics, `Kernels.risk] do
    match compileEntrypoint env entry with
    | .error e => throw (IO.userError e)
    | .ok r => IO.FS.writeBinFile ((entry.toString.drop 8).toString ++ ".so") r.elfBytes
