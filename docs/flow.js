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
