async function start() {
  self.postMessage({phase:'runtime'});
  importScripts('pyodide.js');
  // Fetch the archive while Pyodide loads its WASM and standard library.
  const [py, archive] = await Promise.all([
    loadPyodide({indexURL:new URL('./',self.location.href).href}),
    fetch('compiler.zip').then(response => {
      if (!response.ok) throw Error('Missing compiler archive');
      return response.arrayBuffer();
    })
  ]);
  self.postMessage({phase:'compiler'});
  py.unpackArchive(archive,'zip');
  py.runPython(`
import json
from rb.play import compile_text

def build_case(source, fixture):
    case = None if fixture is None else json.loads(fixture)
    if fixture is not None and not isinstance(case,dict):
        raise ValueError("Expected a JSON test object")
    return json.dumps(compile_text(source, case))
`);
  return py.globals.get('build_case');
}
start().then(compile => {
  self.onmessage = ({data:{id,source,fixture}}) => {
    try {
      self.postMessage({id,result:JSON.parse(compile(source,fixture))});
    } catch (err) { self.postMessage({id,error:String(err)}); }
  };
  self.postMessage({ready:true});
}).catch(err => self.postMessage({startupError:String(err)}));
