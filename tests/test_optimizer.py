import csv
import json
from pathlib import Path
import unittest

from rb.ir import encode
from rb.language import Program
from rb.compiler import Compiler
from rb.profile import analyze

ROOT = Path(__file__).resolve().parent.parent


class OptimizerTests(unittest.TestCase):
    def test_exact_binaries_and_profile(self):
        for source in (ROOT/"examples").glob("*.root"):
            blob = encode(source.read_text())
            self.assertEqual(blob, source.with_suffix(".rbb").read_bytes())
            for impl in ("rootbit","v05"):
                compiler = Compiler(Program(blob), impl == "rootbit")
                code, _ = compiler.build()
                self.assertEqual(code,(ROOT/"bench/bin"/impl/(source.stem+".so")).read_bytes())
                info = analyze(compiler)
                self.assertEqual(info["elf_bytes"],len(code))
                self.assertTrue(0 < info["min_instructions"] <= info["max_instructions"])
                self.assertEqual(sum(s["slots"] for s in info["sections"])*8+120,len(code))

    def test_traces(self):
        profiles=json.loads((ROOT/"bench/profiles.json").read_text())
        with (ROOT/"bench/results.csv").open() as f:
            totals={(r["implementation"],r["program"],int(r["tag"]),int(r["seed"])):int(r["compute_units"])
                    for r in csv.DictReader(f)}
        self.assertEqual(len(totals),165)
        self.assertEqual(len(profiles),30)
        for p in profiles:
            self.assertEqual(p["total_cu"],totals[p["implementation"],p["program"],p["tag"],p["seed"]])
            self.assertEqual(p["instructions"],sum(s["instructions"] for s in p["sections"]))

    def test_keep_checks(self):
        for mode in (False,True):
            for op,guard in [("+","<"),("-", "<"),("*",">"),("/","=="),("%","==")]:
                src=f"program arithmetic\ninput x:u64 y:u64\nlet z = x {op} y\naccept"
                _,asm=Compiler(Program(encode(src)),mode).build()
                self.assertIn("goto error_11",asm)
                self.assertIn(" "+guard+" ",asm)
            for src in ["account s owned v:u64\ns.v = 2", "let q = unknown + 3",
                        "fn f(x,y) = x+y\nlet z = f(1)"]:
                with self.assertRaises(ValueError):
                    Compiler(Program(encode("program test\n"+src+"\naccept")),mode).build()

if __name__=="__main__":
    unittest.main()
