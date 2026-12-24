if (["#results", "#submit"].includes(location.hash)) location.replace("/beta/cli/" + location.hash);
import {feedback} from './feedback.js?v=2';
const $=id=>document.getElementById(id);
const cases=['Reject zero','Accept small increments','Allow exactly 100','Reject 101 and above','Handle large u64 inputs','Preserve the previous balance'];
const initial=$('src').value;
let worker,timeout,interval,start,tries=0,hint=false,passed=null,finished=false,card;
const elapsed=()=>Math.floor((performance.now()-start)/1000);
const time=n=>[Math.floor(n/60),n%60].map(x=>String(x).padStart(2,'0')).join(':');
function checks(results){
  passed=results?results.filter(x=>x===null).length:null;
  $('score').textContent=(passed??'—')+' / 6';
  $('checks').replaceChildren(...cases.map((name,i)=>{
    const el=document.createElement('li');
    el.textContent=name;
    if(results)el.className=results[i]?'fail':'ok';
    return el;
  }));
}
function lock(busy){
  $('src').readOnly=busy;
  for(const id of ['reset','run','stop'])$(id).disabled=busy;
}
function unavailable(){
  clearTimeout(timeout);
  worker?.terminate();
  worker=null;
  if(start!==undefined){
    lock(false);
    $('status').textContent='Compiler stopped. Try again or finish with feedback.';
  }else{
    $('loading').textContent='Compiler unavailable. Check your connection and retry.';
    $('start').disabled=false;
  }
}
function boot(retry=false){
  try{
    worker=new Worker('runner.js');
    timeout=setTimeout(unavailable,60000);
    worker.onerror=unavailable;
    worker.onmessage=({data})=>{
      clearTimeout(timeout);
      if(data.unavailable)return unavailable();
      if(data.ready){
        if(retry)return execute();
        $('intro').hidden=true;
        $('exercise').hidden=false;
        $('task').focus();
        checks();
        start=performance.now();
        interval=setInterval(()=>$('clock').textContent=time(elapsed()),250);
        return;
      }
      lock(false);
      if(data.error){
        checks();
        $('status').textContent='Check the program. '+data.error;
        return;
      }
      checks(data.results);
      if(passed===6)return finish(true);
      $('status').textContent=data.results.find(Boolean)+' Edit the code and run again.';
    };
  }catch{unavailable();}
}
$('start').onclick=()=>{
  $('start').disabled=true;
  $('loading').textContent='Loading the browser compiler (14 MB). Your timer has not started.';
  boot();
};
function execute(){
  tries++;
  timeout=setTimeout(unavailable,15000);
  worker.postMessage($('src').value);
}
$('run').onclick=()=>{
  if(finished||$('run').disabled)return;
  lock(true);
  $('status').textContent='Compiling and running six checks…';
  if(worker)execute();else boot(true);
};
$('hint').ontoggle=()=>{if($('hint').open)hint=true;};
$('src').oninput=()=>{checks();$('status').textContent='Run the checks on your changes.';};
$('src').onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();$('run').click();}};
$('reset').onclick=()=>{$('src').value=initial;$('src').oninput();$('src').focus();};
$('stop').onclick=()=>finish(false);

function finish(success){
  if(finished)return;
  finished=true;
  const seconds=elapsed();
  clearInterval(interval);
  worker?.terminate();
  $('exercise').hidden=true;
  $('result').hidden=false;
  $('headline').textContent=success?(seconds<300?'Under five minutes!':'All six checks passed.'):'Thanks for trying.';
  $('headline').focus();
  const score=passed===null?'No current score':passed+'/6 checks';
  $('recap').textContent=[score,time(seconds),tries+' run'+(tries===1?'':'s'),hint?'Hint used':'No hint'].join(' · ');
  const more=new URL('/playground/wasm/',location.origin);
  const project=encodeURIComponent(JSON.stringify({v:1,source:$('src').value,fixture:JSON.stringify({
    inputs:{amount:5},accounts:{state:{value:2}},expect:{'state.value':7}})}));
  if(project.length<16000)more.hash='project='+project;
  $('more').href=more.href;
  const text=success?'I passed all 6 checks in the @rootbitlang Solana counter challenge in '+time(seconds)+'. Can you beat my time?':
    'I tried the @rootbitlang Solana counter challenge. Can you pass all six checks?';
  $('tweet').href='https://twitter.com/intent/tweet?'+new URLSearchParams({text,url:'https://rootbit.org/beta/'});
  draw(success,seconds,score);
  feedback({seconds,tries,hint,passed,success});
}
async function draw(success,seconds,score){
  $('copy').disabled=true;
  $('native').hidden=true;
  await document.fonts.ready;
  const canvas=$('card'),ctx=canvas.getContext('2d');
  ctx.fillStyle='#062e26';ctx.fillRect(0,0,1200,600);
  ctx.drawImage(document.querySelector('.brand img'),65,55,80,80);
  ctx.fillStyle='#fff9ec';ctx.font='800 43px Manrope';ctx.fillText('Rootbit',162,111);
  ctx.font='26px monospace';ctx.fillStyle='#abddc2';ctx.fillText('SOLANA  /  COUNTER 01',72,235);
  ctx.font='800 78px Manrope';ctx.fillStyle='#a0ffcb';ctx.fillText('Challenge',70,332);
  ctx.fillText(success?'complete.':'attempted.',70,418);
  ctx.font='30px monospace';ctx.fillText('rootbit.org/beta/',72,530);
  for(let i=0;i<60;i++){
    ctx.save();ctx.translate(918,300);ctx.rotate(i*Math.PI/30);
    ctx.fillStyle=i%5?'#398975':'#b1ffcb';ctx.fillRect(-2,-217,4,i%5?12:25);ctx.restore();
  }
  ctx.textAlign='center';ctx.font='bold 88px monospace';ctx.fillStyle='#fff9ec';ctx.fillText(time(seconds),918,315,340);
  ctx.font='28px monospace';ctx.fillStyle='#a0ffcb';ctx.fillText(score,918,378,345);
  canvas.setAttribute('aria-label',score+' in '+time(seconds));
  canvas.toBlob(blob=>{
    if(!blob)return;
    card=new File([blob],'rootbit-counter.png',{type:'image/png'});
    $('copy').disabled=false;
    $('native').hidden=!navigator.canShare?.({files:[card]});
  });
}
$('copy').onclick=async()=>{
  try{
    await navigator.clipboard.write([new ClipboardItem({'image/png':card})]);
    $('sharing').textContent='Card copied. Choose Post on X and paste the image into your post.';
  }catch{
    const img=new Image();img.src=URL.createObjectURL(card);img.alt=$('card').getAttribute('aria-label');
    img.style.width='100%';$('card').replaceWith(img);$('copy').hidden=true;
    $('sharing').textContent='Right-click or long-press the image to copy it, then paste it into X.';
  }
};
$('native').onclick=async()=>{
  try{await navigator.share({files:[card],text:'Try the Solana counter challenge at https://rootbit.org/beta/'});}
  catch(e){if(e.name!=='AbortError')$('sharing').textContent='Use Copy card instead.';}
};
