const {chromium}=require('playwright-core');
const path=require('node:path');
const cards=require('./social-pages.json');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true});
 try{
 const page=await browser.newPage({viewport:{width:1200,height:600}});
 await page.route('**/*',r=>{
  const file=new URL(r.request().url()).pathname;
  if(!['/tools/social-art.html','/docs/favicon.svg','/docs/manrope.woff2'].includes(file))return r.abort();
  return r.fulfill({path:path.join(__dirname,'..',file)});
 });
 await page.goto('https://preview.invalid/tools/social-art.html');
 await page.evaluate(()=>document.fonts.ready);
 for(const [slug,[title,kind,description,mark]] of Object.entries(cards)){
   await page.evaluate(([slug,title,kind,mark])=>{
    for(const [selector,value] of Object.entries({p:kind,h1:title,footer:'rootbit.org/'+slug+'/',span:mark}))
     document.querySelector(selector).textContent=value;
   },[slug,title,kind,mark]);
   await page.screenshot({path:path.join(__dirname,'../docs/cards/'+slug.replace('/','-')+'-v7.png')});
 }
 }finally{await browser.close()}
})();
