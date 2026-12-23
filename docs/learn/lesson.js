const byId = id => document.getElementById(id);
const amount = byId('amount');
const run = byId('run');
const result = byId('result');
let worker, timer;
function stop(){
  clearTimeout(timer);
  if(worker) worker.terminate();
  worker = null;
  run.disabled = false;
}
function preview(){
  stop();
  result.textContent = '';
  const n = amount.value;
  run.disabled = !/^(0|[1-9][0-9]{0,8})$/.test(n);
  byId('preview').textContent = run.disabled ? 'Enter an integer from 0 to 999999999.' :
    Number(n)>1000000 ? 'Rejected · state stays at 41' : 'Accepted · state.value becomes '+(2*Number(n));
}
amount.oninput = preview;
for(const b of document.querySelectorAll('[data-value]')){
  b.onclick = () => {amount.value = b.dataset.value; preview();};
}
run.onclick = () => {
  preview();
  if(run.disabled) return;
  run.disabled = true;
  result.textContent = 'Loading the browser compiler…';
  const finish = text => {stop(); result.textContent = text;};
  const fail = () => finish('Compiler unavailable. Check your connection and retry.');
  try { worker = new Worker('/compiler.js'); } catch {return fail();}
  timer = setTimeout(fail,90000);
  worker.onerror = fail;
  worker.onmessage = ({data}) => {
    if(data.ready) return worker.postMessage({id:1,source:byId('source').textContent,
      fixture:JSON.stringify({status:Number(amount.value)>1000000?13:0,inputs:{amount:Number(amount.value)},accounts:{state:{value:41}}}),compact:false});
    if(data.error) return finish(data.error);
    try{
      const r = JSON.parse(data.result);
      if(r.caseError) return finish(r.caseError);
      finish((r.trace.status===0?'Accepted · state.value = '+r.trace.state['state.value']:'Rejected · no write')+
        ' · '+atob(r.elf).length+' ELF bytes');
    }catch{fail();}
  };
};
preview();
