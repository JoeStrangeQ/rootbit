const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
function node() {
  return {children:[],setAttribute(k,v){this[k]=v},append(x){this.children.push(x)},replaceChildren(){this.children=[]}};
}
async function test(){
  const elements = {};
  const el = id => elements[id] ??= node();
  el('external').checked=true;
  const data=JSON.parse(fs.readFileSync('docs/explore/ecosystem.json'));
  const run = ok => vm.runInNewContext(fs.readFileSync('docs/explore/ecosystem.js','utf8'),{
    document:{createElement:node,getElementById:el},fetch:async()=>({ok,json:async()=>data})
  });
  await run(true);
  const rows=()=>el('repo-list').children;
  assert(rows().length>0);
  assert(rows().every(row=>!/^srmessisol\//i.test(row.children[0].textContent)));
  const external=rows().length;
  assert.equal(external,Object.entries(data.repositories).filter(([k,v])=>!/^srmessisol\//i.test(k)&&v>0).length);
  for(const repo of data.capped) assert(el('history-note').textContent.includes(repo));
  el('external').checked=false;
  el('external').onchange();
  assert(rows().length>external);
  assert.equal(rows().reduce((sum,row)=>sum+row.children[1].value,0),data.paths);
  assert.equal(el('ecosystem-stats').children[3].children[0].textContent,data.pypi_last_month??'N/A');
  await run(false);
  assert.match(el('sample-date').textContent,/unavailable/);
}
test().catch(error=>{console.error(error);process.exitCode=1});
