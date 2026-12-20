const bytes=s=>Uint8Array.from(atob(s),ch=>ch.charCodeAt(0));
let runtime;
self.onmessage=async({data:{id,elf,wire}})=>{
  try{
    if(!runtime){
      importScripts('litesvm.js');
      runtime=wasm_bindgen({module_or_path:'litesvm_bg.wasm'});
    }
    await runtime;
    const {cu}=JSON.parse(wasm_bindgen.measure(bytes(elf),...wire.map(bytes)));
    postMessage({id,cu});
  }catch(e){
    postMessage({id,error:'LiteSVM · '+String(e),reset:e instanceof WebAssembly.RuntimeError});
  }
};
