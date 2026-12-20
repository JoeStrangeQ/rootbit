"""Regenerate the compiler's test fixtures without third-party toolchains."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
from rb import codec,ir
from rb.compiler import compile_program

def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(data)
for p in (base/'examples').glob('*.root'):
    src=p.read_text()
    b=ir.encode(src)
    write(p.with_suffix('.rbb'),b)
    for name,blob,opt in [('rootbit',b,True),('v05',b,False),('v061',codec.encode(src),True)]:
        write(base/'bench/bin'/name/(p.stem+'.so'),compile_program(blob,opt)[0])
for p in (base/'examples/v08').glob('*.root'):
    write(p.with_suffix('.so'),compile_program(ir.encode(p.read_text()))[0])
for folder in ['suite','defi']:
    for p in (base/folder/'src').glob('*/program.root'):
        blob=ir.encode(p.read_text())
        if folder=='suite':write(p.with_suffix('.rbb'),blob)
        write(base/folder/'bin/rootbit'/(p.parent.name+'.so'),compile_program(blob)[0])
for folder in ["protocols","examples/v09","examples/v11"]:
    for p in (base/folder).glob('*.root'):
        write(p.with_suffix('.so'),compile_program(ir.encode(p.read_text()))[0])
for p in (base/'integrated').glob('*.root'):
    write(base/'integrated/bin/rootbit'/(p.stem+'.so'),compile_program(ir.encode(p.read_text()))[0])
