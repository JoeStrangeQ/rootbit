export const header='platform,python_version,compiler_version,install_method,elapsed_seconds,success,retries,assisted,failure_stage'
export const title='[D01] First Rootbit attempt'
const pattern=/^(Windows|Linux|macOS),(3\.1[0-4]|Other|Otro),4\.1\.0\.dev[26],wheel,(\d{1,9}(?:\.\d{1,3})?),([01]),(\d{1,3}),([01]),(environment|install|quickstart|verify|other)?$/
export function parse(row) {
  const m=pattern.exec(row)
  if(!m || !Number(m[3]) || (m[4]==='1')===Boolean(m[7])) throw Error('Invalid kit result')
  return {version:row.split(',')[2],platform:m[1],python:m[2],seconds:Number(m[3]),success:Number(m[4]),retries:Number(m[5]),help:Number(m[6]),stage:m[7]||''}
}
export function csv(text) {
  const lines=text.trim().split(/\r?\n/)
  if(lines.length!==2 || lines[0]!==header) throw Error('Expected the original kit CSV')
  parse(lines[1])
  return lines[1]
}
export async function digest(bytes) {
  const hash=await crypto.subtle.digest('SHA-256',bytes)
  return Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')
}
export async function report(row,rating,experience,feedback) {
  parse(row)
  if(!/^(10|[1-9])$/.test(rating) || !['new','some','regular'].includes(experience) ||
     !['none','install','guide','cli','test','verification'].includes(feedback)) throw Error('Invalid survey')
  const body=['First-time user · I consent to this public result.',header,row,
    'Ease: '+rating+'/10','Solana: '+experience,'Improve: '+feedback].join('\n')
  const approval='D01 approved '+await digest(new TextEncoder().encode(body))
  return {body:body+'\n\nMaintainer review code (after validation only)\n`'+approval+'`',approval}
}
export async function reviewed(issues,comments) {
  const seen=new Set(), rows=[]
  for(const issue of issues){
    if(rows.length===10)break
    const id=issue.user?.id
    if(issue.pull_request || issue.title!==title || !Number.isSafeInteger(id) || seen.has(id) ||
       issue.user.type!=='User' || !Number.isSafeInteger(issue.number) || !issue.labels?.some(l=>l.name==='d01-reviewed'))continue
    const text=(issue.body||'').replaceAll('\r','').trim()
    const lines=text.split('\n')
    let entry,proposal
    try{
      const rating=lines[3].slice(6,-3)
      entry={...parse(lines[2]),rating:Number(rating)}
      proposal=await report(lines[2],rating,lines[4].slice(8),lines[5].slice(9))
    }catch{continue}
    if(proposal.body!==text)continue
    const reviews=await comments(issue.number)
    if(!reviews.some(c=>c.user?.id===225593775 && c.body?.trim()===proposal.approval))continue
    seen.add(id)
    rows.push(entry)
  }
  return rows
}
export function metrics(rows) {
  const n=rows.length
  const count=fn=>rows.filter(fn).length
  const rate=(name,num,goal)=>({name,value:n?num*100/n:null,goal,unit:'%',num})
  return [
    rate('Completed',count(r=>r.success),90),
    rate('Completed under 5 min',count(r=>r.success && r.seconds<300),80),
    rate('Completed unaided',count(r=>r.success && !r.help),80),
    {name:'Mean ease rating',value:n?rows.reduce((s,r)=>s+r.rating,0)/n:null,goal:8,unit:'/10'}
  ]
}
