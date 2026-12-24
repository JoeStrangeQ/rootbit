(()=>{
 const bar=document.createElement('div');
 bar.className='flow-track';document.body.append(bar);
 const end=document.querySelector('.endmark'),meter=document.querySelector('.meter');
 if(meter){
  const update=()=>{
   const n=Number(document.querySelector('.examples [aria-pressed=true]').textContent.replace(',',''));
   meter.style.setProperty('--fill',n>10000?'100%':Math.max(.75,n*.0098)+'%');
   meter.style.setProperty('--tone',n>10000?'#ffc68a':'#8fffc0');
  };
  document.querySelector('.examples').addEventListener('click',update);
  update();
 }
 let frame=0;
 const reduce=matchMedia('(prefers-reduced-motion:reduce)');
 function paint(){
   frame=0;
   const distance=document.documentElement.scrollHeight-innerHeight;
   bar.style.transform='scaleX('+(distance>0?Math.max(0,Math.min(scrollY/distance,1)):0)+')';
   if(end)end.style.setProperty('--shift',reduce.matches||document.getElementById('motion')?.getAttribute('aria-label')==='Play animation'?'0px':(Math.min(innerHeight,end.getBoundingClientRect().top)*.09-36)+'px');
 }
 function schedule(){if(!frame)frame=requestAnimationFrame(paint)}
 addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);paint();
})();

// A single directory drives search and the navigation at the end of every page.
(() => {
 const sections = [
   ['Build', [['/docs/','Documentation'],['/learn/','Learn Rootbit'],['/playground/','LiteSVM playground'],['/playground/wasm/','WebAssembly playground'],['/packages/','Packages']]],
   ['Inspect', [['/verification/','Verification'],['/benchmarks/','Benchmarks'],['/settlement/','Settlement replays'],['/cloud/','Compare builds'],['/explore/','Observatory']]],
   ['Project', [['/4.0/','Version 4.0'],['/releases/','Release notes'],['/builders/','Built with Rootbit'],['/community-token/','Community token'],['/beta/cli/','CLI study']]]
 ];
 const searchLabels = {
   '/verification/':'Verification and proofs',
   '/playground/':'LiteSVM playground and step debugger',
   '/benchmarks/':'Benchmarks · Compute units and ELF size',
   '/settlement/':'Historical settlement benchmarks and replays'
 };
 const more = [
   ['/','Rootbit home'],['/beta/','Browser challenge · Paused'],['/docs/#install','Install the compiler'],
   ['/docs/#types','Types and account constraints'],['/docs/#test','Test a program'],
   ['/playground/#fees','Example · Fee limits'],['/playground/#orders','Example · Order book'],
   ['https://github.com/SrMessiSOL/rootbit/blob/main/LANGUAGE.md','Language reference ↗']
 ];
 function element(tag, label, parent) {
   const node=document.createElement(tag);
   node.textContent=label;
   parent.append(node);
   return node;
 }
 function link(parent,[href,label]){
   const a=element('a',label,parent);
   a.href=href;
   if(location.pathname===href)a.setAttribute('aria-current','page');
   return a;
 }
 const directory=document.createElement('div');
 directory.className='rb-directory';
 directory.setAttribute('role','navigation');
 directory.setAttribute('aria-label','Site directory');
 const bottom=document.querySelector('body > .bottom');
 document.body.insertBefore(directory,bottom);
 const intro=element('div','',directory);
 const home=link(intro,more[0]);
 home.textContent='Rootbit';
 const mark=document.createElement('img');
 mark.src='/mark.svg';mark.alt='';mark.width=34;mark.height=28;
 home.prepend(mark);
 const launch=element('button','Search site',intro);
 for(const [title,items] of sections){
   const column=element('div','',directory);
   element('strong',title,column);
   for(const item of items)link(column,item);
 }
 const search=document.getElementById('finder')||document.createElement('dialog');
 search.id='finder';
 search.setAttribute('aria-label','Search Rootbit');
 if(!search.isConnected)document.body.append(search);
 const head=element('div','',search);
 const input=element('input','',head);
 input.type='search';
 input.placeholder='Search pages and examples';
 input.setAttribute('aria-label','Search pages and examples');
 const countLabel=element('span','',head);
 countLabel.className='rb-count';
 countLabel.setAttribute('role','status');
 const close=element('button','Esc',head);
 close.setAttribute('aria-label','Close search');
 close.onclick=()=>search.close();
 const results=element('div','',search);
 results.id='resultsList';
 const entries=[];
 for(const [title,items] of [...sections,['Shortcuts',more]]){
   for(const item of items){
     const a=link(results,[item[0],searchLabels[item[0]] || item[1]]);
     element('span',title,a);
     entries.push(a);
   }
 }
 const message=element('p','',results);
 message.setAttribute('role','status');
 const hint=element('div','↑ ↓   Navigate       Enter   Open',search);
 hint.className='rb-hint';
 function filter(){
   const terms=input.value.toLowerCase().trim().split(/\s+/);
   let count=0;
   for(const a of entries){
     const label=(a.firstChild.textContent+' '+a.lastChild.textContent+' '+a.pathname).toLowerCase();
     a.hidden=!terms.every(term=>label.includes(term));
     if(!a.hidden)count++;
   }
   countLabel.textContent=count===1?'1 result':count+' results';
   message.textContent=count?'':'No matches. Try “fees”, “docs” or “playground”.';
   message.hidden=Boolean(count);
   results.scrollTop=0;
 }
 function open(){
   if(document.querySelector('dialog[open]'))return;
   document.dispatchEvent(new Event('rootbit:search'));
   input.value='';filter();search.showModal();input.focus();
 }
 const buttons=[launch,document.querySelector('#searchOpen')];
 if(!buttons[1]){
   const band=document.querySelector('.flow-band');
   if(band){
     const button=element('button','Search',band);
     button.className='rb-find';
     buttons.push(button);
   }
 }
 for(const button of buttons.filter(Boolean)){
   button.onclick=open;
   button.setAttribute('aria-haspopup','dialog');
   button.setAttribute('aria-controls','finder');
 }
 document.addEventListener('keydown',e=>{
   if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'&&!e.altKey){
     e.preventDefault();open();
   }
 });
 input.oninput=filter;
 search.onclick=e=>{if(e.target===search||e.target.closest('a'))search.close()};
 search.onkeydown=e=>{
   const shown=entries.filter(a=>!a.hidden);
   if(e.target===input&&e.key==='Enter'){e.preventDefault();shown[0]?.click();return}
   if(!shown.length||!['ArrowUp','ArrowDown'].includes(e.key))return;
   e.preventDefault();
   const index=shown.indexOf(e.target);
   if(e.key==='ArrowDown')shown[(index+1)%shown.length].focus();
   else if(index===0)input.focus();
   else shown[index<0?shown.length-1:index-1].focus();
 };
})();
