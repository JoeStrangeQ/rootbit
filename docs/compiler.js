const base='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
async function boot(){
  importScripts(base+'pyodide.js');
  const py=await loadPyodide({indexURL:base});
  const bundle=await fetch('compiler.zip');
  if(!bundle.ok) throw Error('Compiler bundle unavailable');
  py.unpackArchive(await bundle.arrayBuffer(),'zip');
  py.runPython(`
from rb.compiler import Compiler
from rb.language import Program
from rb.ir import encode
from rb.client import interface,typed
from rb.profile import analyze
from rb.dev import simulate
from rb.fixture import pack,writable_state
import base64,json
def build(source,fixture,compact):
    if len(source.encode())>16384:raise ValueError("Source exceeds 16 KiB")
    c=Compiler(Program(encode(source)))
    c.compact_errors=compact
    binary,listing=c.build()
    abi=interface(c.p)
    output=dict(assembly=listing,idl=abi,typescript=typed(abi),profile=analyze(c),
        elf=base64.b64encode(binary).decode())
    if fixture.strip():
        try:
            case=json.loads(fixture)
            output['wire']=[base64.b64encode(x).decode() for x in pack(c.p,case)]
            trace=simulate(c,binary,case)
            if trace["status"]==0:
                output["writes"]=[(k,base64.b64encode(b).decode()) for k,b in writable_state(c.p,trace["state"])]
            trace['state']={k:str(v) for k,v in trace['state'].items()}
            output['trace']=trace
        except Exception as e:
            output['caseError']=str(e)
    return json.dumps(output)
`);
  const build=py.globals.get("build");
  self.onmessage=({data})=>{
    try{
      const result=build(data.source,data.fixture,data.compact);
      postMessage({id:data.id,result});
    }catch(e){postMessage({id:data.id,error:String(e)})}
  };
  postMessage({ready:true,source:py.FS.readFile('finance.root',{encoding:'utf8'}),fixture:py.FS.readFile('case.json',{encoding:'utf8'})});
}
boot().catch(e=>postMessage({error:String(e)}));
