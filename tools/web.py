"""Build a static playground. The pinned Pyodide runtime loads on demand."""
import sys,json,shutil
from pathlib import Path
dest=Path(sys.argv[1])
dest.mkdir(parents=True,exist_ok=True)
shutil.copy('LICENSE',dest/'LICENSE.txt')
mods={p.name:p.read_text() for p in Path('rb').glob('*.py') if p.stem not in ('project','registry','lsp','legacy')}
mods['play.py']=mods['play.py'].replace('from http.server import BaseHTTPRequestHandler, HTTPServer','').split('class Handler')[0]
(dest/'modules.json').write_text(json.dumps(mods))
(dest/'compiler.js').write_text("""const url='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
let engine;
async function init(){
  importScripts(url+'pyodide.js');
  const py=await loadPyodide({indexURL:url});
  const files=await (await fetch('modules.json')).json();
  py.FS.mkdir('rb');
  for (const [name,body] of Object.entries(files))py.FS.writeFile('rb/'+name,body);
  py.runPython('from rb.play import compile_text; import json');
  return py;
}
self.onmessage=async ({data})=>{
  try{
    const py=await (engine??=init());
    py.globals.set('source',data.source);
    const result=JSON.parse(py.runPython('json.dumps(compile_text(source))'));
    self.postMessage({id:data.id,result});
  }catch(e){self.postMessage({id:data.id,result:{error:String(e.message).trim().split('\\n').pop()}})}
};
""")
s=Path('rb/play.html').read_text().replace('LOCAL PLAYGROUND','BROWSER PLAYGROUND').replace('Compile ↗','Compile').replace('Save ELF ↓','Save ELF')
s=s.replace('select{background:#293e48','select{appearance:none;padding-right:32px;background:linear-gradient(45deg,transparent 50%,white 50%) right 16px center/5px 5px no-repeat,linear-gradient(135deg,white 50%,transparent 50%) right 11px center/5px 5px no-repeat #293e48')
examples={name:Path(path).read_text() for name,path in [('Bounded quote','examples/v11/proof.root'),('AMM swap','integrated/swap.root'),('Stake','integrated/stake.root'),('Repay','integrated/repay.root'),('Order fill','integrated/fill.root')]}
s=s.replace('<strong>Program.root</strong>','<select aria-label="Examples" id="example">'+''.join('<option>'+k+'</option>' for k in examples)+'</select>')
s=s.replace('</footer>',"""</footer><p><small>Runs in your browser using Pyodide. The first load downloads the runtime. Use sample programs only. No audit or deployment support. <a style="color:#b6fa82" href="LICENSE.txt">MIT license</a></small></p>""")
s=s.replace('let compiled,version=0;',"""let compiled,version=0;
const examples="""+json.dumps(examples)+""";
$('example').onchange=()=>{$('src').value=examples[$('example').value];build()};
let worker,job;
function compile(source,id){
 if(!worker)worker=new Worker('compiler.js');
 if(job)job({error:'Replaced'});
 return new Promise(resolve=>{
 job=resolve;
 worker.onmessage=({data})=>{if(data.id===id){resolve(data.result);job=null}};
 worker.onerror=()=>{worker.terminate();worker=null;resolve({error:'Compiler unavailable. Reload to retry.'})};
 worker.postMessage({source,id});
 });
}""")
a=s.index(" const r=await fetch")
b=s.index(' compiled=v;',a)
s=s[:a]+""" const v=await compile($('src').value,n);if(n!==version)return;if(v.error)throw Error(v.error);
"""+s[b:]
(dest/'index.html').write_text(s)
