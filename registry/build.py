"""Build the public read-only package catalog from reviewed local modules."""
import sys,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
from rb.project import validate
from rb.compiler import compile_program
from rb.ir import encode
from rb.registry import index
source=base/'rb/stdlib'
dest=base/'registry/public'
dest.mkdir(exist_ok=True)
versions=index(str(dest)) if (dest/'index.json').exists() else {}
current={}
for p in sorted(source.glob('*.root')):
    data=p.read_bytes()
    compile_program(encode('program smoke\n'+data.decode()+'\naccept'))
    h=validate(data)
    key=p.stem+'@0.9.0'
    if versions.setdefault(key,h)!=h:raise ValueError('cannot replace '+key)
    current[key]=h
    (dest/(h+'.root')).write_bytes(data)
for path,entries in [(dest,versions),(source,current)]:
    (path/'index.json').write_text(json.dumps(entries,indent=2,sort_keys=True)+'\n')
index(str(dest))
(dest/'index.html').write_text('<!doctype html><meta name="viewport" content="width=device-width"><title>Rootbit packages</title><style>body{font:18px system-ui;background:#0a1721;color:#eef9f8;margin:6vw;max-width:860px}a{color:#63ead5}code{overflow-wrap:anywhere}section{border-top:1px solid #507078;padding:24px 0}</style><h1>Rootbit packages</h1><p>0.9 development preview · <a href="index.json">Machine-readable index</a></p>'+''.join(f'<section><a href="{h}.root">{k}</a><p><code>rootbit install {k} --sha256 {h}</code></p></section>' for k,h in sorted(versions.items())))
