'use strict';
const base='/playground/wasm/';
async function load(){
  importScripts(base+'pyodide.js');
  const py=await loadPyodide({indexURL:new URL(base,location.href).href});
  const [bundle,tests]=await Promise.all([fetch(base+'compiler.zip'),fetch('vault.py?v=5')]);
  if(!bundle.ok||!tests.ok)throw Error('Missing compiler or challenge');
  py.unpackArchive(await bundle.arrayBuffer(),'zip');
  py.runPython(await tests.text());
  const evaluate=py.globals.get('evaluate');
  self.onmessage=({data})=>{
    try{postMessage(JSON.parse(evaluate(data)));}
    catch(error){
      const message=String(error).trim().split('\n').pop().replace(/^\w+Error: /,'');
      postMessage({error:message.slice(0,300)});
    }
  };
  postMessage({ready:true});
}
load().catch(()=>postMessage({unavailable:true}));
