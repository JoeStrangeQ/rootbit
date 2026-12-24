import {csv,digest,parse,report,title,metrics,reviewed} from './results.mjs?v=6'
const el=id=>document.getElementById(id)
const button=el('study').querySelector('button')
const expected=el('digest').textContent
el('archive').onchange=async event=>{
  const file=event.target.files[0]
  el('match').textContent=''
  if(!file)return
  try {
    const ok=file.size<1000000 && await digest(await file.arrayBuffer())===expected
    if(event.target.files[0]===file)el('match').textContent=ok?'Verified · ZIP matches the reviewed kit.':'Mismatch. Do not use this file.'
  }catch{el('match').textContent='Could not verify. Compare the digest manually.'}
}
for(let i=1;i<=10;i++)el('rating').add(new Option(String(i),String(i)))
let row
el('csv').onchange=async event=>{
  const file=event.target.files[0]
  row=null
  el('consent').checked=false
  button.disabled=true
  el('review').textContent=''
  if(!file)return
  try {
    if(file.size>1024)throw Error()
    const result=csv(await file.text())
    if(event.target.files[0]!==file)return
    const r=parse(result)
    el('review').textContent=[r.platform,'Python '+r.python,r.version+' wheel',r.seconds+' seconds',
      r.success?'Completed':'Incomplete at '+r.stage,r.retries+' retries',r.help?'Assisted':'No help'].join(' · ')
    row=result
    button.disabled=false
  }catch{el('review').textContent='Use the original single-row CSV exported by this kit.'}
}
el('study').onsubmit=async event=>{
  event.preventDefault()
  if(!row || !el('study').reportValidity())return
  const values=[row,el('rating').value,el('experience').value,el('feedback').value]
  const {body}=await report(...values)
  if(!el('consent').checked || !el('first').checked || row!==values[0])return
  const url=new URL('https://github.com/SrMessiSOL/rootbit/issues/new')
  url.search=new URLSearchParams({title,body})
  location.assign(url)
}
async function read(path){
  const res=await fetch('https://api.github.com/repos/SrMessiSOL/rootbit/issues'+path,
    {credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(12000)})
  if(!res.ok||res.headers.get('link')?.includes('rel="next"'))throw Error('Incomplete data')
  return res.json()
}
async function dashboard(){
  const issues=await read('?state=all&labels=d01-reviewed&sort=created&direction=asc&per_page=100')
  const all=await reviewed(issues,n=>read('/'+n+'/comments?per_page=100'))
  const rows=all.filter(r=>r.version==='4.1.0.dev6')
  const n=rows.length
  el('status').textContent=n?n+' reviewed · '+(n<5?'Waiting for at least five first-time users.':'Awaiting a human decision on D01.'):'0 reviewed · Waiting for the first verified attempt.'
  el('status').textContent+=' · dev6 cohort · '+(all.length-n)+' earlier results excluded.'
  for(const metric of metrics(rows)){
    const card=document.createElement('article')
    const value=document.createElement('strong')
    const caption=document.createElement('span')
    card.append(metric.name,value)
    value.textContent=n?Number(metric.value.toFixed(1))+metric.unit:'—'
    if(n){
      const bar=document.createElement('progress')
      bar.max=metric.unit==='%'?100:10
      bar.value=metric.value
      bar.setAttribute('aria-label',metric.name)
      card.append(bar)
    }
    caption.textContent=(n && metric.num!==undefined?metric.num+' of '+n+' · ':'')+'Target ≥ '+metric.goal+metric.unit
    card.append(caption)
    el('metrics').append(card)
  }
}
dashboard().catch(()=>{el('status').textContent='Reviewed results unavailable. Check GitHub or try again later.'})
