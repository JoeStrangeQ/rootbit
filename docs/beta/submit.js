const endpoint='https://wzdphapdcgokumyhogxu.supabase.co/rest/v1/rpc/submit_rootbit_timed';
const key='sb_publishable_sICYF2169UNhssrH2tLsXQ_n1cC-qRE';
export const available=Boolean(endpoint&&key);
export async function submit(payload,token){
  if(!available)throw Error('Unavailable');
  const response=await fetch(endpoint,{method:'POST',credentials:'omit',referrerPolicy:'no-referrer',
    headers:{apikey:key,'Content-Type':'application/json'},signal:AbortSignal.timeout(12000),
    body:JSON.stringify({data:payload,token})});
  if(!response.ok||await response.json()!==true)throw Error('Not confirmed');
}

export async function leaders(){
  const response=await fetch(new URL('rootbit_vault_board',endpoint),{
    headers:{apikey:key},credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer',
    signal:AbortSignal.timeout(12000)});
  if(!response.ok)throw Error('Leaderboard unavailable');
  return response.json();
}

export async function clock(action,params={}){
  try{
    const response=await fetch(new URL(action+'_rootbit_clock',endpoint),{
      method:'POST',headers:{apikey:key,'Content-Type':'application/json'},
      credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store',
      signal:AbortSignal.timeout(8000),body:JSON.stringify(params)});
    if(response.ok)return await response.json();
  }catch{/* Offline attempts can still run locally. */}
  return null;
}
