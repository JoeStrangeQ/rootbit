(()=>{

// Recorded fees.root artifacts from Rootbit v4.0.0. No live compilation on the landing page.
const files=["program fees\ntype Bps = u64 0..10000\ninput requested:u64\naccount config mut owned fee:Bps\nlet rate:Bps = Bps(requested)\nconfig.fee = rate\naccept", "52 42 06 01 0c 00 04 00 66 65 65 73\n09 00 72 65 71 75 65 73 74 65 64 01\n00 3a 03 00 75 36 34 06 00 63 6f 6e\n66 69 67 03 00 6d 75 74 05 00 6f 77\n6e 65 64 03 00 66 65 65 04 00 72 61\n74 65 01 00 3d 0b 00 5f 5f 72 62 32\n34 5f 74 6d 70 31 01 00 2e 00 01 00\n00 00 01 00 00 00 00 00 00 01 02 00\n00 00 03 00 00 00 00 01 00 02 00 03\n00 02 03 00 00 00 06 00 00 00 00 04\n00 05 00 06 00 07 00 02 00 03 00 06\n04 00 00 00 00 00 00 00 01 1d 04 07\n00 03 04 00 01 00 00 00 00 00 00 00\n00 06 05 00 00 00 00 00 00 00 01 1b\n04 07 00 03 04 00 01 10 27 00 00 00\n00 00 00 0a 06 00 00 00 02 00 00 00\n01 08 00 09 00 03 01 00 06 07 00 00\n00 00 00 00 00 01 1d 03 08 00 01 00\n00 00 00 00 00 00 00 06 08 00 00 00\n00 00 00 00 01 1b 03 08 00 01 10 27\n00 00 00 00 00 00 0a 09 00 00 00 02\n00 00 00 01 0a 00 09 00 03 08 00 06\n0a 00 00 00 00 00 00 00 01 1d 03 0a\n00 01 00 00 00 00 00 00 00 00 06 0b\n00 00 00 00 00 00 00 01 1b 03 0a 00\n01 10 27 00 00 00 00 00 00 0e 0c 00\n00 00 04 00 00 00 01 04 00 0b 00 07\n00 09 00 03 0a 00 0d 0d 00 00 00 00\n00 00 00 00", "00000  79 12 00 00 00 00 00 00   ld64 r2, [r1+0]\n00001  55 02 21 00 01 00 00 00   if r2 != 1 goto error_1\n00002  71 12 0a 00 00 00 00 00   ld8 r2, [r1+10]\n00003  55 02 21 00 01 00 00 00   if r2 != 1 goto error_4\n00004  79 12 58 00 00 00 00 00   ld64 r2, [r1+88]\n00005  55 02 21 00 08 00 00 00   if r2 != 8 goto error_6\n00006  79 12 70 28 00 00 00 00   ld64 r2, [r1+10352]\n00007  55 02 21 00 08 00 00 00   if r2 != 8 goto error_8\n00008  79 12 30 00 00 00 00 00   ld64 r2, [r1+48]\n00009  79 13 80 28 00 00 00 00   ld64 r3, [r1+10368]\n00010  5d 32 20 00 00 00 00 00   if r2 != r3 goto error_9\n00011  79 12 38 00 00 00 00 00   ld64 r2, [r1+56]\n00012  79 13 88 28 00 00 00 00   ld64 r3, [r1+10376]\n00013  5d 32 1d 00 00 00 00 00   if r2 != r3 goto error_9\n00014  79 12 40 00 00 00 00 00   ld64 r2, [r1+64]\n00015  79 13 90 28 00 00 00 00   ld64 r3, [r1+10384]\n00016  5d 32 1a 00 00 00 00 00   if r2 != r3 goto error_9\n00017  79 12 48 00 00 00 00 00   ld64 r2, [r1+72]\n00018  79 13 98 28 00 00 00 00   ld64 r3, [r1+10392]\n00019  5d 32 17 00 00 00 00 00   if r2 != r3 goto error_9\n00020  79 12 60 00 00 00 00 00   ld64 r2, [r1+96]\n00021  a5 02 17 00 00 00 00 00   if r2 < 0 goto error_13\n00022  79 12 60 00 00 00 00 00   ld64 r2, [r1+96]\n00023  25 02 15 00 10 27 00 00   if r2 > 10000 goto error_13\n00024  79 12 78 28 00 00 00 00   ld64 r2, [r1+10360]\n00025  bf 20 00 00 00 00 00 00   mov r0, r2\n00026  a5 00 12 00 00 00 00 00   if r0 < 0 goto error_13\n00027  25 00 11 00 10 27 00 00   if r0 > 10000 goto error_13\n00028  bf 02 00 00 00 00 00 00   mov r2, r0\n00029  bf 29 00 00 00 00 00 00   mov r9, r2\n00030  a5 09 0e 00 00 00 00 00   if r9 < 0 goto error_13\n00031  25 09 0d 00 10 27 00 00   if r9 > 10000 goto error_13\n00032  7b 91 60 00 00 00 00 00   st64 [r1+96], r9\n00033  b7 00 00 00 00 00 00 00   mov r0, 0\n00034  95 00 00 00 00 00 00 00   exit\nerror_1:\n00035  b7 00 00 00 01 00 00 00   mov r0, 1\n00036  95 00 00 00 00 00 00 00   exit\nerror_4:\n00037  b7 00 00 00 04 00 00 00   mov r0, 4\n00038  95 00 00 00 00 00 00 00   exit\nerror_6:\n00039  b7 00 00 00 06 00 00 00   mov r0, 6\n00040  95 00 00 00 00 00 00 00   exit\nerror_8:\n00041  b7 00 00 00 08 00 00 00   mov r0, 8\n00042  95 00 00 00 00 00 00 00   exit\nerror_9:\n00043  b7 00 00 00 09 00 00 00   mov r0, 9\n00044  95 00 00 00 00 00 00 00   exit\nerror_13:\n00045  b7 00 00 00 0d 00 00 00   mov r0, 13\n00046  95 00 00 00 00 00 00 00   exit"],runs=[{"case": 0, "status": 0, "state": {"config.fee": 25}}, {"case": 1, "status": 0, "state": {"config.fee": 10000}}, {"case": 2, "status": 13, "state": {"config.fee": 25}}],mask="M0 57h20l10 19L57 17h64l13 25-24 32H98l30 36h-25L73 74H59l9-17h34l11-16-5-8H68L31 112Z M125 0h15v15h-15z";
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s));
const pre=$('.lab pre'),motion=$('#motion'),surface=$('.art canvas'),ctx=surface.getContext('2d');
let stage=0,blend=[1,0,0],paused=false,time=0,frame=0,px=0,py=0,rx=0,ry=0,visible=true;
function select(s,i){all(s).forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)))}
const assembly=files[2].split('\n');
const requestStart=assembly.findIndex(line=>line.startsWith('00024 '));
// The recorded IR checks config.fee, the requested rate and the stored result.
// Match the rate operand, since all three bounds encode the same literal.
const irLines=files[1].split('\n');
const rateCheck=irLines.findIndex(line=>line.endsWith('01 1b 03 08 00 01 10 27'));
function code(i){
example=i;select('.choose button:not(#copy)',i);
const lines=files[i].split('\n');
const target=i===2?requestStart+3:i===1?rateCheck:lines.findIndex(line=>line.includes('10000'));
$('#location').textContent=['Type constraint','Little-endian bytes','Branch instruction'][i];
$('#literal').textContent=i===1?'10 27':'10,000';
pre.replaceChildren();lines.forEach((line,j)=>{
const row=document.createElement('span');
row.className=j===target?'listing focus-line':'listing';
pre.append(row);
const number=document.createElement('span');number.textContent=String(j+1).padStart(2,'0')+'   ';row.append(number);
for(const word of line.split(/(\b(?:account|type|let|input|program|accept|mut|owned|goto|if|exit|\d+)\b)/)){
const t=document.createElement(/^\d+$/.test(word)?'em':/^(account|type|let|input|program|accept|mut|owned|goto|if|exit)$/.test(word)?'b':'code');t.textContent=word;row.append(t)
}pre.append('\n')});
const focus=pre.querySelector('.focus-line');
pre.scrollTop=focus ? focus.offsetTop-2*parseFloat(getComputedStyle(pre).lineHeight) : 0;
// Keep the IR literal and branch expression visible even when the encoded bytes need horizontal scrolling.
pre.scrollLeft=i!==0 && focus ? Math.max(0,focus.offsetWidth-pre.clientWidth) : 0;
pre.classList.remove('show');void pre.offsetWidth;pre.classList.add('show');
$('#summary').textContent=['7 lines · Rootbit','340 bytes · RB 6.1','496 bytes · ELF'][i];

}
all('.choose button:not(#copy)').forEach((b,i)=>b.onclick=()=>code(i));
$('#asm').onclick=()=>code(2);
$('#copy').onclick=async e=>{const b=e.currentTarget;try{await navigator.clipboard.writeText(files[example]);b.textContent='Copied'}catch{const r=document.createRange();r.selectNodeContents(pre);window.getSelection().removeAllRanges();window.getSelection().addRange(r);b.textContent='Selected'}setTimeout(()=>b.textContent='Copy',1500)};
function test(i){select('.examples button',i);let r=runs[i],o=$('output');const request=[25,10000,10001][i];
$('#request').textContent=request.toLocaleString('en-US');
$('#stored').textContent=r.state['config.fee'].toLocaleString('en-US');
$('.trace').classList.toggle('rejected',Boolean(r.status));
o.style.color=r.status?'#ffc68a':'';o.textContent=(r.status?'Rejected · error '+r.status+' · ':'Accepted · ')+'config.fee = '+r.state['config.fee']}
all('.examples button').forEach((b,i)=>b.onclick=()=>test(i));test(0);


const m=document.createElement('canvas');m.width=280;m.height=224;const g=m.getContext('2d');g.scale(2,2);g.fill(new Path2D(mask));const pixels=g.getImageData(0,0,280,224).data;
let seed=523;const rand=()=>((seed=seed*16807%2147483647)/2147483647),points=[];
for(let y=0;y<224;y+=3)for(let x=0;x<280;x+=3){
if(!pixels[(x+y*280)*4+3])continue;
let edge=!pixels[(x+(y+3)*280)*4+3]||!pixels[(x-3+y*280)*4+3]||!pixels[(x+3+y*280)*4+3]||!pixels[(x+(y-3)*280)*4+3];
for(let z=0;z<(edge?11:1);z++){
let n=points.length,k=n%3,u=Math.floor(n/3)%48-23.5,v=Math.floor(n/144)-10;
points.push({x:(x-140)*1.6,y:(y-112)*1.6,z,edge,k,u,v,j:rand(),a:rand()*6.283});
}}
const grid=points.length/144,bytes=files[2].split('\n').map(line=>line.slice(7,30).replace(/ /g,'')).join('');
const field=$('#fibers'),ink=field.getContext('2d'),reduce=matchMedia('(prefers-reduced-motion: reduce)');
function fibers(t){
 const w=field.width,h=field.height;
 ink.clearRect(0,0,w,h);
 const mobile=w<=850;
 const wash=ink.createLinearGradient(0,0,w,0);
 wash.addColorStop(0,'#51ffa40e');wash.addColorStop(.3,'#51ffa405');wash.addColorStop(.72,'#61fdb65c');wash.addColorStop(1,'#41dca87a');
 ink.strokeStyle=wash;
 for(let i=0;i<54;i++){
   const q=i/54;
   ink.beginPath();
   for(let x=0;x<=w+8;x+=8){
    const u=x/w;
    const y=(mobile?.72:.66)+(.11+.09*q)*Math.sin(u*6.7+q*2.9+t*.32)+(.08+q*.09)*Math.sin(u*10-q*2-t*.28)+.13*Math.cos(u*3+t*.27);
    ink.lineTo(x,h*(mobile?.72+(y-.72)*.49:y));
   }
   ink.globalAlpha=i%7===0?.65:.27;ink.lineWidth=i%7===0?1:.65;ink.stroke();
 }
}
function draw(){
fibers(reduce.matches?0:time);

const scale=surface.width/640;ctx.setTransform(scale,0,0,scale,0,0);ctx.clearRect(0,0,640,558);
const t=reduce.matches?2:time,spin=Math.sin(t*.72)*.065+rx*.15,tilt=.93+ry*.12,dx=320+rx*16,dy=272+Math.sin(t*1.4)*6+ry*10;
ctx.fillStyle='#54826a';for(let y=38;y<540;y+=22)for(let x=12;x<640;x+=22){ctx.globalAlpha=.34*Math.max(0,1-Math.hypot(x-320,y-280)/360);ctx.fillRect(x,y,1.8,1.8)}
ctx.globalAlpha=1;
for(let i=0;i<30;i++){
const y=76+i*13.5,x=30+((i*71+t*36)%548);
ctx.fillStyle='#83edb5';ctx.globalAlpha=.04+.09*Math.sin(i*1.4+t)**2;ctx.fillRect(x,y,7+i%6*4,1)}
const [a,b,c]=blend;
ctx.font="9px monospace";
ctx.save();
ctx.translate(dx,dy);
ctx.rotate(t*.045);
for(let i=0;i<96;i++){
 const major=i%12===0;
 ctx.rotate(Math.PI/48);
 ctx.fillStyle=major?'#a1ffcfaa':'#88feba42';
 ctx.fillRect(-.65,222,1.3,major?9:3);
}
ctx.restore();
for(const p of points){
let {x,y,z,k,u,j}=p,v=p.v+10-grid/2;
let reveal=paused?1:Math.min(1,Math.max(0,(t-j*.43)/.84));reveal=1-(1-reveal)**3;
const X=dx+((x-y*.19)*Math.cos(spin)-y*Math.sin(spin)-z*1.7)*a+((u-v)*5.35)*b+((u*10)+k*3)*c+(1-reveal)*Math.cos(p.a)*300;
const Y=dy+(y*tilt+x*(-.13+spin)+z*5-18)*a+((u+v)*2.15+(k-1)*102)*b+(v*8.5+k*2)*c+(1-reveal)*Math.sin(p.a)*300;
const light=(1+Math.cos(x*.012+y*.009-t*1.7))*.5;
ctx.fillStyle=z?'#56e8a4':light>.85?'#d7ffed':'#80ffc2';
ctx.globalAlpha=reveal*(a*(z?.12+.61*(1-z/11):.54+.46*light)+b*(.42+.5*(k===0||Math.abs(u)>22||Math.abs(v)>grid/2-2))+c*(.25+.72*light));
if(c>.85&&k===0){ctx.fillText(bytes[(Math.floor(u+24+48*(v+grid/2))+Math.floor(t*5))%bytes.length],X,Y);continue}
let r=a*(z?2.5:4.15)+b*3.4+c*1.5;ctx.fillRect(X,Y,r,r)
}
ctx.globalAlpha=1;
ctx.strokeStyle='#608972';ctx.lineWidth=1;
for(const x of [56,584])for(const y of [59,489]){ctx.beginPath();ctx.moveTo(x-5,y);ctx.lineTo(x+5,y);ctx.moveTo(x,y-5);ctx.lineTo(x,y+5);ctx.stroke()}
}
function size(){field.width=field.clientWidth;field.height=field.clientHeight;surface.width=Math.min(1600,Math.round(surface.clientWidth*devicePixelRatio));surface.height=Math.round(surface.width*558/640);draw()}
let example=0,last=null,elapsed=0;
const labels=all('.controls span'),timeline=$('.controls'),dial=$('.orbit'),durations=[3.4,3.2,3.2];
function advance(dt){
 elapsed+=dt;
 while(elapsed>=durations[stage]){
   elapsed-=durations[stage];
   stage=(stage+1)%3;
 }
 if(!labels[stage].hasAttribute('aria-current')){
  labels.forEach(label=>label.removeAttribute('aria-current'));
  labels[stage].setAttribute('aria-current','step');
  $('.readout b').textContent=['01 / SOURCE','02 / INTERMEDIATE','03 / INSTRUCTIONS'][stage];
  $('.readout span').textContent=['FEES.ROOT','340 B · IR','496 B · ELF'][stage];
 }
 const progress=reduce.matches?1:elapsed/durations[stage];
 timeline.style.setProperty('--elapsed',progress);
 if(!reduce.matches)dial.style.setProperty('--angle',((stage+progress)*120)+'deg');
 const t=Math.min(1,elapsed/.88),mix=t*t*t*(10+t*(6*t-15));
 blend=blend.map((_,i)=>i===stage?mix:i===(stage+2)%3?1-mix:0);
 if(time<1||reduce.matches)blend=blend.map((_,i)=>+(i===stage));
}
function loop(now){
 frame=0;
 if(paused||!visible||document.hidden){last=null;return}
 if(last===null)last=now;
 const dt=(now-last)/1000;
 if(dt>=.032){
  last=now;time+=dt;
  rx+=(px-rx)*.12;ry+=(py-ry)*.12;
  const previous=stage;advance(dt);
  if(!reduce.matches||stage!==previous)draw()
 }
 frame=requestAnimationFrame(loop)
}
function sync(){
 motion.textContent=paused?'▷':'Ⅱ';
 motion.setAttribute('aria-label',paused?'Play animation':'Pause animation');
 if(paused||!visible||document.hidden){cancelAnimationFrame(frame);frame=0;last=null}
 else if(!frame)frame=requestAnimationFrame(loop)
}
motion.onclick=()=>{paused=!paused;sync()};
reduce.onchange=()=>{rx=ry=0;advance(0);draw()};
surface.onpointermove=e=>{const box=surface.getBoundingClientRect();px=2*(e.clientX-box.left)/box.width-1;py=2*(e.clientY-box.top)/box.height-1};
surface.onpointerleave=()=>px=py=0;
document.addEventListener('visibilitychange',sync);new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()}).observe(surface);
window.addEventListener('resize',size);advance(0);size();code(0);sync();
const journey=$('#journey'),flight=$('.flight'),sheets=all('.sheet'),chapters=all('.flight article');
const fragments=[files[0],irLines.slice(rateCheck-3,rateCheck+4).join('\n'),assembly.slice(requestStart,requestStart+7).map(l=>l.slice(2,5)+'  '+l.slice(33).trim()).join('\n')];
sheets.forEach((sheet,i)=>{
 const heading=document.createElement('strong');
 heading.textContent=['fees.root   /   7 lines','fees.rbb   /   340 B','fees.so   /   496 B'][i];
 sheet.append(heading);
 for(const part of fragments[i].split(/(10000|10 27)/)){
  const el=document.createElement(/^(10000|10 27)$/.test(part)?'mark':'span');
  el.textContent=part;sheet.append(el);
 }
});
let queued=false;
function travel(){
 queued=false;
 const rect=journey.getBoundingClientRect();
 const height=flight.clientHeight;
 const p=Math.max(0,Math.min(1,-rect.top/(rect.height-height)));
 const current=Math.round(2*p),still=reduce.matches||paused;
 const pos=still?current:2*p;
 flight.style.setProperty('--pct',p*100+'%');
 flight.style.setProperty('--drift',still?'0px':p*140+'px');
 $('.tour-skip span').textContent='0'+(current+1)+' / 03';
 chapters.forEach((item,i)=>{
  item.hidden=i!==current;
  const delta=i-pos;
  item.style.opacity=1-Math.pow(Math.abs(delta)*2,4)*.32;
  item.style.transform='translateY('+delta*34+'px)';
  const sheet=sheets[i],d=Math.abs(delta);
  sheet.style.zIndex=300-Math.round(100*d);
  sheet.style.opacity=Math.max(0,1-d*.57);
  sheet.style.transform='translate(-50%,-50%) translateY('+delta*39+'%) translateZ('+(-d*155)+'px) rotateX('+(9+d*30)+'deg) rotateY('+(-10+delta*12)+'deg) rotateZ('+(2+delta*7)+'deg)';
 });
}
function scheduleTravel(){if(!queued){queued=true;requestAnimationFrame(travel)}}
window.addEventListener('scroll',scheduleTravel,{passive:true});
window.addEventListener('resize',scheduleTravel);
motion.addEventListener('click',scheduleTravel);
reduce.addEventListener('change',scheduleTravel);
travel();


})();
