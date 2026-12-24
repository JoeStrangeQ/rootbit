import {submit,available} from './submit.js?v=5';
import {refresh,duration} from './board.js?v=5';
const $=id=>document.getElementById(id);
export function feedback({ms,token,success,seconds,tries,hint,passed}){
  if(!available){
    $('feedback').hidden=true;
    $('review').hidden=false;
    $('review').textContent='Private feedback is temporarily unavailable. No data has been sent.';
    return;
  }
  const id=crypto.randomUUID();
  for(let i=1;i<=10;i++)$('rating').add(new Option(i,i));
  $('entry').hidden=!success;
  const alias=$('alias'), wallet=$('wallet');
  $('publish').onchange=()=>{
    alias.required=success && $('publish').checked;
    $('aliasField').hidden=alias.disabled=!alias.required;
    if(alias.disabled)alias.value='';
  };
  $('publish').onchange();
  $('feedback').oninput=()=>{alias.setCustomValidity('');wallet.setCustomValidity('');};
  function identity(){
    const consent=$('contact').checked;
    $('identity').hidden=!consent;
    wallet.disabled=!consent;
    if(!consent)wallet.value='';
    for(const key of ['address']){
      $(key).required=consent;
      $(key).disabled=!consent;
      if(!consent)$(key).value='';
    }
    const email=$('channel').value==='Email';
    $('addressLabel').firstChild.textContent=email?'Email address':'X handle';
    $('address').type=email?'email':'text';
    $('address').pattern=email?'[^\\s@]+@[^\\s@]+\\.[^\\s@]+':'@?[a-zA-Z0-9_]{1,15}';
    $('address').placeholder=email?'name@example.org':'@username';
  }
  $('contact').onchange=identity;
  $('channel').onchange=()=>{$('address').value='';identity();};
  identity();
  let payload;
  $('feedback').onsubmit=e=>{
    e.preventDefault();
    if(!$('feedback').reportValidity())return;
    const consent=$('contact').checked;
    const publish=success && $('publish').checked;
    const address=consent?$('address').value.trim():null;
    if(publish && alias.value.toLowerCase()===address?.replace(/^@/,'').toLowerCase()){
      alias.setCustomValidity('Choose a nickname different from your X handle.');
      return alias.reportValidity();
    }
    const w=consent?wallet.value.trim():'';
    if(w && !validWallet(w)){
      wallet.setCustomValidity('Enter a Solana public address or leave this blank.');
      return wallet.reportValidity();
    }
    payload={wallet:w||null,publish,alias:publish?alias.value:null,id,challenge:'vault-v1',seconds,tries,hint,passed,rating:Number($('rating').value),
      comment:$('comment').value.trim(),consent,username:null,
      channel:consent?$('channel').value:null,address};
    $('summary').textContent=[
      publish?'Public leaderboard: '+alias.value+' · '+duration(ms):'No leaderboard entry',
      w?'Private wallet: '+w:'',
      'my-vault · '+duration(ms)+' · '+tries+' runs',
      (passed===null?'Not scored':passed+'/3 checks')+' · Hint '+(hint?'used':'not used'),
      'Ease: '+payload.rating+'/10',
      payload.comment,
      consent?'Contact allowed: '+payload.channel+' · '+payload.address:'No follow-up contact'
    ].filter(Boolean).join('\n');
    $('send').textContent=publish?'Send and publish time':'Send privately';
    $('feedback').hidden=true;
    $('review').hidden=false;
    $('delivery').textContent='Only send if you agree to share these details with Rootbit for this study.';
  };
  $('edit').onclick=()=>{$('review').hidden=true;$('feedback').hidden=false;payload=null;};
  $('send').onclick=async()=>{
    if(!payload)return;
    $('send').disabled=$('edit').disabled=true;
    $('delivery').textContent='Sending…';
    try{
      await submit(payload,payload.publish?token:null);
      $('feedback').reset();
      const shared=payload.publish;
      payload=null;
      $('review').textContent=shared?'Time submitted. Your feedback stays private.':'Thank you. Your feedback was received privately.';
      if(shared)refresh();
    }catch{
      $('delivery').textContent='Could not confirm receipt. You can retry the same submission.';
      $('send').disabled=false;
    }
  };
}

function validWallet(value){
  if(!/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(value))return false;
  const alphabet='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
  let n=0n,bytes=value.match(/^1*/)[0].length;
  for(const c of value)n=n*58n+BigInt(alphabet.indexOf(c));
  while(n){bytes++;n>>=8n;}
  return bytes===32;
}
