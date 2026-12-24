'use strict';
function trace(result){
  const steps=result.steps;
  if(!steps.length)return;
  const lines=$('src').value.split('\n');
  $('debug').hidden=false;
  $('seek').max=steps.length-1;
  $('state').textContent=JSON.stringify(result.state,null,2);
  let index=0;
  function draw(i){
    index=i;
    const step=steps[i];
    $('seek').value=i;
    $('position').textContent='Step '+(i+1)+' / '+steps.length+' · '+result.local_cu+' local instructions'+
      (result.local_cu>steps.length?' · trace truncated':'');
    $('line').textContent=step.line ? step.line+'  '+lines[step.line-1] : 'Compiler-generated or unmapped';
    $('insn').textContent='PC '+step.pc+'   '+step.instruction;
    $('section').textContent=step.section;
    $('regs').replaceChildren(...step.registers.map((value,k)=>{
      const cell=document.createElement('code');
      cell.textContent='r'+k+'  '+value;
      if(i && value!==steps[i-1].registers[k])cell.className='changed';
      return cell;
    }));
    $('prev').disabled=!i;
    $('next').disabled=i===steps.length-1;
    const next=steps.findIndex((s,n)=>n>i&&s.line&&s.line!==step.line);
    $('jump').disabled=next<0;
    $('jump').onclick=()=>draw(next);
  }
  $('prev').onclick=()=>draw(index-1);
  $('next').onclick=()=>draw(index+1);
  $('seek').oninput=()=>draw(Number($('seek').value));
  draw(0);
}
(()=>{
  const key='rootbit.play.v1';
  const notice=message=>$('notice').textContent=message;
  const snapshot=()=>JSON.stringify({v:1,source:$('src').value,fixture:$('fixture').value});
  function load(raw){
    if(!raw || raw.length>65536)throw Error();
    const data=JSON.parse(raw);
    if(data.v!==1||typeof data.source!=='string'||typeof data.fixture!=='string'||
       data.source.length>16384||data.fixture.length>16384)throw Error();
    reset();
    $('src').value=data.source;
    $('fixture').value=data.fixture;
    $('example').selectedIndex=-1;
    $('status').textContent='Review the project before running it.';
  }
  function save(){
    if(!$('autosave').checked)return;
    try{
      const data=snapshot();
      if(data.length>65536||$('src').value.length>16384||$('fixture').value.length>16384)throw Error();
      localStorage.setItem(key,data);
      $('restore').disabled=false;
      notice('Draft saved on this device.');
    }catch{notice('Could not save. Check storage access and project size.');}
  }
  $('src').addEventListener('input',save);
  $('fixture').addEventListener('input',save);
  $('autosave').onchange=()=>{$('autosave').checked?save():notice('Autosave off. Previous draft retained.');};
  $('forget').onclick=()=>{
    try{localStorage.removeItem(key);$('restore').disabled=true;$('autosave').checked=false;notice('Draft cleared.');}
    catch{notice('Storage unavailable.');}
  };
  $('restore').onclick=()=>{
    try{load(localStorage.getItem(key));notice('Restored local draft.');}
    catch{notice('Draft unavailable.');}
  };
  $('share').onclick=()=>{
    const fragment=encodeURIComponent(snapshot());
    if(fragment.length>16000||$('src').value.length>16384||$('fixture').value.length>16384){
      notice('Project too large for a link. Shorten the source or test case.');return;
    }
    $('link').value=location.origin+location.pathname+'#project='+fragment;
    $('sharing').showModal();
    $('link').select();
  };
  $('copy').onclick=async()=>{
    try{await navigator.clipboard.writeText($('link').value);$('sharing').close();notice('Project link copied.');}
    catch{$('link').select();notice('Select and copy the link manually.');}
  };
  $('cancel').onclick=()=>$('sharing').close();
  try{$('restore').disabled=!localStorage.getItem(key);}catch{notice('Local storage unavailable.');}
  if(location.hash.startsWith('#project=')){
    const fragment=location.hash.slice(9);
    try{
      if(fragment.length>16000)throw Error();
      load(decodeURIComponent(fragment));
      notice('Shared project. Local draft untouched.');
    }catch{notice('Invalid project link.');}
  }else build();
})();
