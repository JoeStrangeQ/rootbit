import LeanSVM.Compiler.Driver
open Lean LeanSVM.Compiler
def main : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{ module := `Finance }] {}
  match compileEntrypoint env `Finance.run with
  | .error e => throw (IO.userError e)
  | .ok r => IO.FS.writeBinFile "full.so" r.elfBytes
