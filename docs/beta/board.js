import {leaders} from './submit.js?v=4';
const $=id=>document.getElementById(id);
export function duration(ms){
  const pad=n=>String(n).padStart(2,'0');
  return pad(Math.floor(ms/60000))+':'+pad(Math.floor(ms/1000)%60)+'.'+String(ms%1000).padStart(3,'0');
}
let generation=0;
export async function refresh(){
  const current=++generation;
  $('refresh').disabled=true;
  $('boardStatus').textContent='Loading times…';
  try{
    const rows=await leaders();
    if(current!==generation)return;
    const out=document.createDocumentFragment();
    for(const row of rows){
      const tr=document.createElement('tr');
      for(const value of ['#'+row.rank_no,row.nickname,duration(row.milliseconds)]){
        const td=document.createElement('td');
        td.textContent=value;
        tr.append(td);
      }
      out.append(tr);
    }
    $('scores').replaceChildren(out);
    $('ranking').hidden=!rows.length;
    $('boardStatus').textContent=rows.length?'':'No public times yet. Finish my-vault and share your time to be first.';
  }catch{
    if(current===generation)$('boardStatus').textContent='Could not refresh times. The challenge still works.';
  }finally{
    if(current===generation)$('refresh').disabled=false;
  }
}
$('refresh').onclick=refresh;
refresh();
