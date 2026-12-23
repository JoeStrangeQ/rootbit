'use strict';
// Only sends public program IDs and signatures to the selected cluster.
async function refreshActivity(row) {
  const network = row.network;
  if (!['mainnet-beta','devnet'].includes(network)) throw Error('Unknown cluster');
  async function rpc(method,params) {
    const response = await fetch('https://api.'+network+'.solana.com',{
      method:'POST',credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',
      headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(15000),
      body:JSON.stringify({jsonrpc:'2.0',id:1,method,params})
    });
    if (!response.ok) throw Error('RPC unavailable');
    const data=await response.json();
    if(data.error) throw Error('RPC error');
    return data.result;
  }
  const sigs=await rpc('getSignaturesForAddress',[row.program,{commitment:'finalized',limit:5}]);
  let available=0, count=0, failed=0, cu=0, metered=0;
  const payers=new Set();
  for(const s of sigs.slice(0,5)){
    const tx=await rpc('getTransaction',[s.signature,{encoding:'jsonParsed',commitment:'finalized',maxSupportedTransactionVersion:0}]);
    if(!tx?.meta) continue;
    available++;
    if(!tx.meta.logMessages?.some(l=>l.startsWith('Program '+row.program+' invoke ['))) continue;
    count++;
    if(tx.meta.err) failed++;
    payers.add(tx.transaction.message.accountKeys[0].pubkey);
    if(Number.isSafeInteger(tx.meta.computeUnitsConsumed)){
      cu+=tx.meta.computeUnitsConsumed;
      metered++;
    }
  }
  return {sampledAt:new Date().toISOString(),available,signatures:sigs,invokingTransactions:count,
    distinctFeePayers:payers.size,failed,meanTransactionCU:metered?cu/metered:null,metered};
}

function renderActivity(article,row,sample,add){
  const detail=add(article,'details','');
  add(detail,'summary','Activity and upgrade authority');
  if(sample){
    if(sample.authority){
      const a=add(detail,'a',sample.authority);
      a.href='https://explorer.solana.com/address/'+encodeURIComponent(sample.authority)+'?cluster='+row.network;
    } else add(detail,'p','No upgrade authority');
    add(detail,'p','Authority observed at slot '+sample.authoritySlot);
  }
  if(row.network==='mainnet-beta'){
    const link=add(detail,'a','Independent verification status ↗');
    link.href='https://verify.osec.io/status/'+encodeURIComponent(row.program);
  }
  const metrics=add(detail,'p','Sample unavailable');
  const display=s=>{
    metrics.textContent=s.invokingTransactions+' invoking transactions · '+s.failed+' failed · '+
      s.distinctFeePayers+' unique fee payers · '+(s.meanTransactionCU==null?'CU unavailable':
      Math.round(s.meanTransactionCU).toLocaleString('en-US')+' mean CU across '+s.metered+' metered transactions')+
      ' · '+s.available+'/'+s.signatures.length+' records retrieved · '+new Date(s.sampledAt).toISOString().slice(0,19)+' UTC';
  };
  if(sample) display(sample);
  const button=add(detail,'button','Refresh every 5 min');
  button.type='button';
  const status=add(detail,'p','Uses the public Solana RPC for the latest five signatures. Only one program refreshes at a time.');
  let running=false;
  async function refresh(){
    if(running || document.hidden || !detail.open || !detail.isConnected) return;
    running=true;
    status.textContent='Checking finalized transactions…';
    try{
      const result=await refreshActivity(row);
      if(activeRefresh===stop){
        display(result);
        status.textContent='Auto-refresh on · activity only';
      }
    }catch{
      if(activeRefresh===stop) status.textContent='RPC unavailable. Last sample retained. Retrying in five minutes.';
    }finally{ running=false; }
  }
  function stop(){
    clearInterval(refreshTimer);
    activeRefresh=null;
    button.textContent='Refresh every 5 min';
    status.textContent='Auto-refresh off';
  }
  detail.ontoggle=()=>{if(!detail.open && activeRefresh===stop) stop();};
  button.onclick=()=>{
    if(activeRefresh===stop) return stop();
    activeRefresh?.();
    activeRefresh=stop;
    button.textContent='Stop refresh';
    refreshTimer=setInterval(refresh,300000);
    refresh();
  };
}
let activeRefresh=null,refreshTimer;
