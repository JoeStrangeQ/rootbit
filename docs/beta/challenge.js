import {clock} from './submit.js?v=5';
let ticket=null;
if (["#results", "#submit"].includes(location.hash)) location.replace("/beta/cli/" + location.hash);
import {feedback} from './feedback.js?v=5';
const $=id=>document.getElementById(id);
import {duration} from './board.js?v=5';
const cases=['Compile my-vault','Run the local test · 21 → 42','Verify 456 bytes and SHA-256'];
const initial=$('src').value;
let worker,timeout,interval,start,tries=0,hint=false,passed=null,finished=false,card;
const elapsed=()=>Math.floor((performance.now()-start)/1000);
const time=n=>[Math.floor(n/60),n%60].map(x=>String(x).padStart(2,'0')).join(':');
function checks(results){
  passed=results?results.filter(x=>x===null).length:null;
  $('score').textContent=(passed??'—')+' / 3';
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
  if(!$('exercise').hidden){
    lock(false);
    $('status').textContent='Compiler stopped. Try again or finish with feedback.';
  }else{
    $('loading').textContent='Compiler unavailable. Check your connection and retry.';
    $('start').disabled=false;
  }
}
function boot(retry=false){
  try{
    worker=new Worker('runner.js?v=5');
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
        $('clock').textContent=time(elapsed());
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
      if(passed===cases.length)return finish(true,data.elf);
      $('status').textContent=data.results.find(Boolean)+' Reset the code and try again.';
    };
  }catch{unavailable();}
}
$('start').onclick=async()=>{
  $('start').disabled=true;
  $('loading').textContent='Loading the browser compiler (14 MB). Your timer is running.';
  if(start===undefined){
    start=performance.now();
    ticket=await clock('start');
    if(typeof ticket!=='string')ticket=null;
    $('mode').textContent=ticket?'Server clock running':'Local practice · no ranking';
  }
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
  $('status').textContent='Compiling and running the original test…';
  if(worker)execute();else boot(true);
};
$('hint').ontoggle=()=>{if($('hint').open)hint=true;};
$('src').oninput=()=>{checks();$('status').textContent='Run the checks on your changes.';};
$('src').onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();$('run').click();}};
$('reset').onclick=()=>{$('src').value=initial;$('src').oninput();$('src').focus();};
$('stop').onclick=()=>finish(false);

async function finish(success,elf){
  if(finished)return;
  finished=true;
  const localMs=Math.max(1,Math.floor(performance.now()-start));

  clearInterval(interval);
  worker?.terminate();
  lock(true);
  $('status').textContent='Checking the server time…';
  const official=success && ticket && elf ? await clock('finish',{token:ticket,elf}) : null;
  const ranked=Number.isInteger(official) && official>0;
  const ms=ranked?official:localMs;
  const seconds=Math.floor(ms/1000);
  $('exercise').hidden=true;
  $('result').hidden=false;
  $('headline').textContent=success?(seconds<300?'Under five minutes!':'Build verified.'):'Thanks for trying.';
  $('headline').focus();
  const score=passed===null?'No current score':passed+'/3 checks';
  $('recap').textContent=[success?'Local tests passed: 1 · 21 → 42 · 456 bytes verified':score,ranked?'Server time':'Local time',duration(ms),tries+' run'+(tries===1?'':'s'),hint?'Hint used':'No hint'].join(' · ');
  const more=new URL('/playground/wasm/',location.origin);
  const project=encodeURIComponent(JSON.stringify({v:1,source:$('src').value,fixture:JSON.stringify({
    inputs:{amount:21},accounts:{state:{value:41}},expect:{'state.value':42}})}));
  if(project.length<16000)more.hash='project='+project;
  $('more').href=more.href;
  const text=success?'I passed the @rootbitlang my-vault build challenge in '+duration(ms)+'. Can you beat my time?':
    'I tried the @rootbitlang Solana my-vault challenge. Can you pass the original test?';
  $('tweet').href='https://twitter.com/intent/tweet?'+new URLSearchParams({text,url:'https://rootbit.org/beta/'});
  draw(success,ms,score,ranked);
  $('timing').textContent=ranked?'Server time confirmed. Submit within one hour to enter the leaderboard.':
    success?'Local result only. Server timing unavailable or expired. You can still share feedback.':'Incomplete attempts are not ranked.';
  feedback({ms,seconds,tries,hint,passed,success:ranked,token:ranked?ticket:null});
}
async function draw(success,ms,score,ranked){
  $('copy').disabled=true;
  $('native').hidden=true;
  await document.fonts.ready;
  const canvas=$('card'),ctx=canvas.getContext('2d');
  ctx.fillStyle='#062e26';ctx.fillRect(0,0,1200,600);
  ctx.drawImage(document.querySelector('.brand img'),65,55,80,80);
  ctx.fillStyle='#fff9ec';ctx.font='800 43px Manrope';ctx.fillText('Rootbit',162,111);
  ctx.font='26px monospace';ctx.fillStyle='#abddc2';ctx.fillText('SOLANA  /  MY-VAULT',72,235);
  ctx.font='800 78px Manrope';ctx.fillStyle='#a0ffcb';ctx.fillText('Challenge',70,332);
  ctx.fillText(success?'complete.':'attempted.',70,418);
  ctx.font='30px monospace';ctx.fillText('rootbit.org/beta/',72,530);
  for(let i=0;i<60;i++){
    ctx.save();ctx.translate(918,300);ctx.rotate(i*Math.PI/30);
    ctx.fillStyle=i%5?'#398975':'#b1ffcb';ctx.fillRect(-2,-217,4,i%5?12:25);ctx.restore();
  }
  ctx.textAlign='center';ctx.font='bold 60px monospace';ctx.fillStyle='#fff9ec';ctx.fillText(duration(ms),918,315,340);
  ctx.font='28px monospace';ctx.fillStyle='#a0ffcb';ctx.fillText(ranked?'Server time':score,918,378,345);
  canvas.setAttribute('aria-label',score+' in '+duration(ms));
  canvas.toBlob(blob=>{
    if(!blob)return;
    card=new File([blob],'rootbit-my-vault.png',{type:'image/png'});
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
  try{await navigator.share({files:[card],text:'Try the Solana my-vault challenge at https://rootbit.org/beta/'});}
  catch(e){if(e.name!=='AbortError')$('sharing').textContent='Use Copy card instead.';}
};
