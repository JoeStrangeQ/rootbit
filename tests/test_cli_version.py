import json
from pathlib import Path
import subprocess
import sys
import unittest

from rb import __version__


ROOT = Path(__file__).resolve().parents[1]


class VersionTest(unittest.TestCase):
    def test_help_uses_release_version(self):
        def run(flag):
            return subprocess.check_output(
                [sys.executable, ROOT / "rootbit.py", flag], text=True
            ).strip()

        version = run("--version")
        self.assertEqual(version, f"Rootbit {__version__}")
        self.assertIn(version, run("--help"))

    def test_editor_version_matches_compiler(self):
        editor = json.loads((ROOT / "editor/package.json").read_bytes())
        self.assertEqual(editor["version"], __version__)
