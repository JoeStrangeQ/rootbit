import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "rootbit.py"


class DevAndClientFixesTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(CLI), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

    def test_dataless_signer_account_and_default_status(self):
        src = "\n".join([
            "program signer_demo",
            "input delta:u64",
            "account state mut owned count:u64",
            "account authority signer",
            "state.count = state.count + delta",
            "accept",
        ])
        cases = [
            {
                "inputs": {"delta": 5},
                "accounts": {"state": {"count": 10}},
                "expect": {"state.count": 15},
            },
            {
                "inputs": {"delta": 5},
                "accounts": {"state": {"count": 10}},
                "unsigned": ["authority"],
                "status": 3,
            },
        ]
        with tempfile.TemporaryDirectory() as td:
            p_src = Path(td) / "signer_demo.root"
            p_cases = Path(td) / "cases.json"
            p_src.write_text(src)
            p_cases.write_text(json.dumps(cases))
            res = self.run_cli("test", str(p_src), str(p_cases))
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            lines = [json.loads(line) for line in res.stdout.strip().splitlines()]
            self.assertEqual(lines[0]["status"], 0)
            self.assertEqual(lines[0]["state"]["state.count"], 15)
            self.assertEqual(lines[1]["status"], 3)

    def test_rust_client_outer_lint_attributes_standalone_and_included(self):
        src = "\n".join([
            "program lint_demo",
            "error Unauthorized = 6000",
            "input amountIn:u64",
            "account vaultState mut owned res:u64",
            "require amountIn > 0 else Unauthorized",
            "vaultState.res = amountIn",
            "accept",
        ])
        with tempfile.TemporaryDirectory() as td:
            p_src = Path(td) / "lint_demo.root"
            p_rs = Path(td) / "lint_demo.rs"
            p_src.write_text(src)
            res = self.run_cli(str(p_src), "--emit", "rs", "-o", str(p_rs))
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            rs_text = p_rs.read_text()
            self.assertNotIn("#![allow", rs_text)
            self.assertIn("#[allow(non_snake_case)]\npub struct Args {", rs_text)
            self.assertIn("#[allow(non_snake_case)]\npub struct Accounts {", rs_text)
            self.assertIn("#[allow(non_upper_case_globals)]\npub const ERROR_Unauthorized: u32 = 6000;", rs_text)

            if shutil.which("rustc"):
                # 1. Standalone crate compilation with warnings denied
                standalone = subprocess.run(
                    ["rustc", "--crate-type", "lib", "-D", "warnings", str(p_rs), "-o", str(Path(td) / "libstandalone.rlib")],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(standalone.returncode, 0, standalone.stderr)

                # 2. Included inside an outer module via include!() with warnings denied
                wrapper = Path(td) / "wrapper.rs"
                wrapper.write_text(f'pub mod client {{\n    include!({json.dumps(str(p_rs))});\n}}\n')
                included = subprocess.run(
                    ["rustc", "--crate-type", "lib", "-D", "warnings", str(wrapper), "-o", str(Path(td) / "libwrapper.rlib")],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(included.returncode, 0, included.stderr)

    def test_help_matches_version(self):
        h = self.run_cli("--help")
        v = self.run_cli("--version")
        self.assertEqual(h.returncode, 0)
        self.assertEqual(v.returncode, 0)
        version_str = v.stdout.strip()
        self.assertIn(version_str, h.stdout)


if __name__ == "__main__":
    unittest.main()
