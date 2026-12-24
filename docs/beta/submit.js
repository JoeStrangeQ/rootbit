const endpoint='';
const key='';
export const available=Boolean(endpoint&&key);
export async function submit(payload){
  if(!available)throw Error('Unavailable');
  const response=await fetch(endpoint,{method:'POST',credentials:'omit',referrerPolicy:'no-referrer',
    headers:{apikey:key,'Content-Type':'application/json'},signal:AbortSignal.timeout(12000),
    body:JSON.stringify({data:payload})});
  if(!response.ok||await response.json()!==true)throw Error('Not confirmed');
}
