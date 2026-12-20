'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const path=require('node:path'),{pathToFileURL}=require('node:url'),{createHash}=require('node:crypto');
const [folder,output]=process.argv.slice(2);
assert(folder&&!fs.existsSync(output));
const files=['index.html',...['B2','B3','B4'].flatMap(ed=>[ed+'/index.html',...['expert','workbench','watch-only','wallet-record','recovery-card'].map(form=>ed+'/release/'+form+'.html')])];
const paths=Object.fromEntries(files.map(f=>[f,path.resolve(folder,f)]));
const urls=new Set(Object.values(paths).map(p=>pathToFileURL(p).href));
const data={rows:[],unexpected:0,hashes:Object.fromEntries(files.map(f=>[f,createHash('sha256').update(fs.readFileSync(paths[f])).digest('hex')]))};
const measure=()=>{
 const marker=[...document.querySelectorAll('.version,.pf-edition,.label.cap')].find(e=>e.offsetWidth&&e.innerText.includes('R3'));
 const controls=[...new Set(document.querySelectorAll('header :is(button,a,select),.pf-mast :is(button,a,select),.bar :is(button,a,select),.strip :is(button,a,select),#theme'))]
   .filter(e=>e.offsetWidth&&!e.disabled&&getComputedStyle(e).visibility==='visible');
 function check(r,e){
  const hit=document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);
  return [r.left>=-1&&r.right<=document.documentElement.clientWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1,
  !!hit&&(e.contains(hit)||e.labels&&[...e.labels].some(l=>l.contains(hit)))];
 }
 let mVisible=0,mHit=0,fragments=0;
 if(marker){
  const walk=document.createTreeWalker(marker,NodeFilter.SHOW_TEXT);
  for(let n=walk.nextNode();n;n=walk.nextNode()){
   if(!n.nodeValue.trim())continue;
   const range=document.createRange();range.selectNodeContents(n);
   for(const r of range.getClientRects()){
    if(!r.width||!r.height)continue;
    fragments++;
    const [visible,hit]=check(r,marker);if(visible)mVisible++;if(hit)mHit++;
   }
  }
 }
 let cVisible=0,cHit=0,overlap=0;
 for(const [i,e] of controls.entries()){
  const r=e.getBoundingClientRect(),[visible,hit]=check(r,e);
  if(visible)cVisible++;if(hit)cHit++;
  for(const b of controls.slice(i+1)){
   const s=b.getBoundingClientRect();
   if(Math.min(r.right,s.right)-Math.max(s.left,r.left)>1&&Math.min(r.bottom,s.bottom)-Math.max(s.top,r.top)>1)overlap++;
  }
 }
 return {title:document.title.includes('R3'),marker:!!marker,fragments,mVisible,mHit,controls:controls.length,cVisible,cHit,overlap,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1};
};
(async()=>{
 const b=await chromium.launch({headless:true});data.version=b.version();
 try{
  const c=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,colorScheme:'dark'});
  await c.route('**/*',r=>urls.has(r.request().url().split(/[?#]/)[0])?r.continue():(data.unexpected++,r.abort()));
  await c.routeWebSocket('**/*',r=>{data.unexpected++;r.close()});
  const p=await c.newPage();
  p.on('pageerror',()=>data.unexpected++);
  for(const file of files){
   await p.goto(pathToFileURL(paths[file]).href);
   await p.waitForSelector('#theme');
   for(const width of [320,360,768,1280,1600]){
    await p.setViewportSize({width,height:width<500?640:900});
    await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
    data.rows.push({file,width,...await p.evaluate(measure)});
   }
  }
  await c.close();
 }finally{await b.close();fs.writeFileSync(output,JSON.stringify(data)+'\n',{flag:'wx'})}
 console.log(data.rows.length,data.unexpected);
})().catch(e=>{console.error(e.name);process.exitCode=1})
