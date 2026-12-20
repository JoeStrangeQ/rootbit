const el=id=>document.getElementById(id);
const worker=new Worker('compiler.js');
const examples=[{source:el('src').value,fixture:el('fixture').value}];
let result,version=0,ready=false;
function status(msg,bad=false){
  el('status').textContent=msg;
  el('status').className=bad?'error':'';
}
function clear(){
  version++;result=null;el('save').disabled=true;
  for(const key of ['stack','cu','bytes'])el(key).textContent='—';
  el('output').textContent='';el('chart').replaceChildren();
  status(ready?'Edited · compile to refresh':'Loading Python and Rootbit…');
}
function show(){
  const key=el('tab').value,chart=el('chart'),out=el('output');
  chart.hidden=key!=='trace';out.style.display=chart.hidden?'block':'none';
  if(!result)return;
  if(chart.hidden){
    out.textContent=typeof result[key]==='string'?result[key]:JSON.stringify(result[key],null,2);
    return;
  }
  chart.replaceChildren();
  if(!result.trace){chart.textContent=result.caseError||'Enter a test case to see the local profile.';return}
  const entries=Object.entries(result.trace.by_section).sort((a,b)=>b[1]-a[1]);
  for(const [label,value] of entries){
    const row=document.createElement('div'),number=document.createElement('span'),bar=document.createElement('div');
    row.className='legend';row.textContent=label;number.textContent=value;row.append(number);
    bar.className='bar';bar.style.width=100*value/entries[0][1]+'%';chart.append(row,bar);
  }
  const state=document.createElement('code');
  state.textContent=JSON.stringify(result.trace.state,(_,v)=>typeof v==='number'&&!Number.isSafeInteger(v)?'see local CLI for exact u64':v);
  chart.append(state);
}
function build(){
  if(!ready)return;
  clear();status('Compiling…');
  worker.postMessage({id:version,source:el('src').value,fixture:el('fixture').value,compact:el('compact').checked});
}
worker.onmessage=({data})=>{
  if(data.ready){
    examples.push(data);ready=true;el('build').disabled=false;el('example').disabled=false;build();return;
  }
  if(data.id!==undefined&&data.id!==version)return;
  if(data.error){status(data.error,true);return}
  result=JSON.parse(data.result);
  el('cu').textContent=result.trace?.local_cu??'—';
  el('bytes').textContent=result.profile.elf_bytes;
  el('stack').textContent=result.profile.stack_bytes;
  el('save').disabled=false;
  status(result.caseError?'Compiled · test failed · '+result.caseError:'Compiled locally',!!result.caseError);
  show();
};
worker.onerror=()=>status('Could not load the compiler. Reload to retry.',true);
el('example').disabled=true;
el('example').onchange=()=>{
  const item=examples[el('example').selectedIndex];el('src').value=item.source;el('fixture').value=item.fixture;build();
};
el('src').oninput=el('fixture').oninput=el('compact').onchange=clear;
el('build').onclick=build;el('tab').onchange=show;
el('save').onclick=()=>{
  if(!result)return;
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(result.elf),x=>x.charCodeAt(0))]));
  a.download='program.so';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
document.onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();build()}};
show();
