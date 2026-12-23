(async () => {
  const el = id => document.getElementById(id);
  const add = (parent,tag,text) => {
    const node = document.createElement(tag);
    node.textContent = text;
    parent.append(node);
    return node;
  };
  const reports = await Promise.all(['mainnet-beta','devnet'].map(async network => {
    const response = await fetch('/explore/'+network+'.json');
    if(!response.ok) throw Error('Missing snapshot');
    const data = await response.json();
    if(data.network !== network) throw Error('Wrong cluster');
    return data;
  }));
  const rows = reports.flatMap(s => s.candidates);
  const unique = key => new Set(rows.map(r => r[key])).size;
  if(el('summary')) {
    el('summary').textContent = rows.length+' network records · '+unique('sha256')+' distinct binaries. Explore format matches →';
    return;
  }
  for(const [label,value] of [['Mainnet',reports[0].candidates.length],['Devnet',reports[1].candidates.length],
      ['Addresses',unique('program')],['Binaries',unique('sha256')]]) {
    const card = add(el('stats'),'section','');
    add(card,'strong',value);
    add(card,'span',label);
  }
  el('coverage').textContent = reports.map(s => s.network+' · header query slot '+s.slot+
    ' · '+s.headers+' matching headers · '+(s.programs===null?'targeted pointer lookups':s.programs+' program accounts')).join(' / ');
  let samples = [];
  try{
    const activity = await fetch('/explore/activity.json');
    if(activity.ok) samples = await activity.json();
    if(!Array.isArray(samples)) samples=[];
  }catch{ /* Preserve inventory when activity is unavailable. */ }
  function draw(){
    if(typeof activeRefresh==='function') activeRefresh();
    const query = el('search').value.trim();
    const hits = rows.filter(r => (!el('network').value || el('network').value===r.network) &&
      (r.program.includes(query) || r.sha256.includes(query.toLowerCase())));
    el('results').replaceChildren();
    el('count').textContent = hits.length+' of '+rows.length+' records · source unverified';
    for(const row of hits.sort((a,b)=>b.elfBytes-a.elfBytes)){
      const article = add(el('results'),'article','');
      add(article,'p',(row.network==='devnet'?'Devnet':'Mainnet')+' · '+row.elfBytes.toLocaleString('en-US')+' bytes');
      const link = add(article,'a',row.program);
      link.href = 'https://explorer.solana.com/address/'+encodeURIComponent(row.program)+'?cluster='+encodeURIComponent(row.network);
      add(article,'p','Last deploy slot '+row.deploySlot+' · observed at '+row.observedSlot);
      if(typeof renderActivity==='function') renderActivity(article,row,
        samples.find(s=>s.network===row.network && s.program===row.program && s.sha256===row.sha256),add);
      const info = add(article,'details','');
      add(info,'summary','SHA-256 and ProgramData');
      add(info,'code',row.sha256+'\n'+row.programData);
    }
  }
  el('network').onchange = el('search').oninput = draw;
  draw();
})().catch(() => {
  const output = document.getElementById('count');
  if(output) output.textContent = 'Could not load snapshot. Use the downloads below.';
});
