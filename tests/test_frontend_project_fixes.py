import tempfile
import unittest
from pathlib import Path
from rb import ir, project
from rb.compiler import Compiler
from rb.language import Program


class TestFrontendProjectFixes(unittest.TestCase):
    def test_error_after_checked_enum_and_contracts(self):
        for decl in ("checked enum Mode A B", "ensures s.v == 1", "invariant s.v >= 0"):
            src = (
                "program p\n"
                f"{decl}\n"
                "error Bad = 16\n"
                "input x:u64\n"
                "account s mut owned v:u64\n"
                "require x > 0 else Bad\n"
                "s.v = 1\n"
                "accept\n"
            )
            c = Compiler(Program(ir.encode(src)))
            elf_bytes, _ = c.build()
            self.assertGreater(len(elf_bytes), 0)

    def test_library_allows_type_declarations_and_namespacing(self):
        lib_src = b"type Bps = u64 0..10000\nstruct Pool fee:Bps reserve:u64\n"
        digest = project.validate(lib_src)
        self.assertEqual(len(digest), 64)
        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "demo"
            project.create(base)
            lib = Path(td) / "rates.root"
            lib.write_bytes(lib_src)
            project.change(base, source=lib)
            main = base / "src" / "main.root"
            main.write_text(
                "program demo\n"
                "use rates as r\n"
                "input bps:r::Bps\n"
                "account p mut owned :r::Pool\n"
                "p.fee = bps\n"
                "accept\n"
            )
            expanded = project.source(main)
            c = Compiler(Program(ir.encode(expanded)))
            elf_bytes, _ = c.build()
            self.assertGreater(len(elf_bytes), 0)

    def test_namespaced_import_preserves_struct_field_names(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "demo"
            project.create(base)
            lib = Path(td) / "mathlib.root"
            lib.write_text(
                "fn fee(x) = x / 100\n"
                "struct Pool fee:u64 reserve:u64\n"
            )
            project.change(base, source=lib)
            main = base / "src" / "main.root"
            main.write_text(
                "program demo\n"
                "use mathlib as m\n"
                "account p mut owned :m::Pool\n"
                "p.fee = m::fee(p.reserve)\n"
                "accept\n"
            )
            expanded = project.source(main)
            self.assertIn("struct m__Pool fee:u64 reserve:u64", expanded)
            c = Compiler(Program(ir.encode(expanded)))
            elf_bytes, _ = c.build()
            self.assertGreater(len(elf_bytes), 0)


if __name__ == "__main__":
    unittest.main()
