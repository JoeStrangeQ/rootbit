"""Fail closed on external action references that use moving tags."""
import re
from pathlib import Path

for workflow in Path('.github/workflows').glob('*.y*ml'):
    for line in workflow.read_text().splitlines():
        if re.search(r'\buses\s*:', line):
            if not re.fullmatch(r'\s*(?:-\s*)?uses: actions/[\w-]+@[a-f0-9]{40}', line):
                raise SystemExit(f'Unpinned or unsupported action in {workflow}')
