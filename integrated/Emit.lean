import LeanSVM.Compiler.Driver
open Lean LeanSVM.Compiler
def main : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{ module := `Cases }] {}
  for entry in [`Cases.swap, `Cases.stake, `Cases.repay, `Cases.fill] do
    match compileEntrypoint env entry with
    | .error e => throw (IO.userError e)
    | .ok r => IO.FS.writeBinFile ((entry.toString.drop 6).toString ++ ".so") r.elfBytes
