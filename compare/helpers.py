"""Check the measured byte stream, including both local helpers."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rb.compiler import Compiler
from rb.language import Program
from rb import ir,helperproof
c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
c.compact_errors=True
binary=Path(sys.argv[1]).read_bytes()
if c.build()[0]!=binary:raise SystemExit('wrong finance ELF')
print(json.dumps(helperproof.prove(binary,c.labels['ratio'],c.labels['power']),indent=2))
