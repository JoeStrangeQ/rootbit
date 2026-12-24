import {submit,available} from './submit.js?v=2';
const $=id=>document.getElementById(id);
export function feedback({seconds,tries,hint,passed}){
  if(!available){
    $('feedback').hidden=true;
    $('review').hidden=false;
    $('review').textContent='Private feedback is temporarily unavailable. No data has been sent.';
    return;
  }
  const id=crypto.randomUUID();
  for(let i=1;i<=10;i++)$('rating').add(new Option(i,i));
  function identity(){
    const consent=$('contact').checked;
    $('identity').hidden=!consent;
    for(const key of ['username','address']){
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
  $('username').pattern='.*\\S.*';
  let payload;
  $('feedback').onsubmit=e=>{
    e.preventDefault();
    if(!$('feedback').reportValidity())return;
    const consent=$('contact').checked;
    payload={id,challenge:'counter-v1',seconds,tries,hint,passed,rating:Number($('rating').value),
      comment:$('comment').value.trim(),consent,username:consent?$('username').value.trim():null,
      channel:consent?$('channel').value:null,address:consent?$('address').value.trim():null};
    $('summary').textContent=[
      'Counter 01 · '+seconds+'s · '+tries+' runs',
      (passed===null?'Not scored':passed+'/6 checks')+' · Hint '+(hint?'used':'not used'),
      'Ease: '+payload.rating+'/10',
      payload.comment,
      consent?'Contact allowed: '+payload.username+' via '+payload.channel+' · '+payload.address:'No follow-up contact'
    ].filter(Boolean).join('\n');
    $('send').textContent='Send privately';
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
      await submit(payload);
      $('feedback').reset();
      payload=null;
      $('review').textContent='Thank you. Your feedback was received privately.';
    }catch{
      $('delivery').textContent='Could not confirm receipt. You can retry the same submission.';
      $('send').disabled=false;
    }
  };
}
