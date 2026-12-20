const bytes=s=>Uint8Array.from(atob(s),ch=>ch.charCodeAt(0));
let runtime;
self.onmessage=async({data:{id,elf,wire,expected}})=>{
  try{
    if(!runtime){
      importScripts('litesvm.js');
      runtime=wasm_bindgen({module_or_path:'litesvm_bg.wasm'});
    }
    await runtime;
    const {cu,writes}=JSON.parse(wasm_bindgen.measure(bytes(elf),...wire.map(bytes)));
    if(expected){
      if(expected.length!==writes.length)throw Error("Writable account count mismatch");
      expected.forEach(([name,encoded],index)=>{
        const want=bytes(encoded), got=writes[index];
        if(!got||got.length!==want.length)throw Error(name+" size mismatch");
        const offset=want.findIndex((v,i)=>v!==got[i]);
        if(offset>=0)throw Error(name+" byte "+offset+" differs · local "+want[offset]+", VM "+got[offset]);
      });
    }
    postMessage({id,cu,matched:expected?.length});
  }catch(e){
    postMessage({id,error:'LiteSVM · '+String(e),reset:e instanceof WebAssembly.RuntimeError});
  }
};
