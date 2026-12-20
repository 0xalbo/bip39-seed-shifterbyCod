'use strict';
const {firefox}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const path=require('node:path'),os=require('node:os'),{pathToFileURL}=require('node:url'),{createHash}=require('node:crypto');
const [folder,output,trial]=process.argv.slice(2);
assert(folder&&!fs.existsSync(output));
const files=['index.html',...['B2','B3','B4'].flatMap(ed=>[ed+'/index.html',...['expert','workbench','watch-only','wallet-record','recovery-card'].map(form=>ed+'/release/'+form+'.html')])];
const paths=Object.fromEntries(files.map(f=>[f,path.resolve(folder,f)]));
const urls=new Set(Object.values(paths).map(p=>pathToFileURL(p).href));
const data={rows:[],unexpected:0,hashes:Object.fromEntries(files.map(f=>[f,createHash('sha256').update(fs.readFileSync(paths[f])).digest('hex')]))};
const measure=()=>{
 const marker=[...document.querySelectorAll('.version,.pf-edition,.label.cap')].find(e=>e.offsetWidth&&e.innerText.includes('R3'));
 const controls=[...document.querySelectorAll('button,input,textarea,select,a[href],summary')].filter(e=>e.offsetWidth&&e.offsetHeight&&e.checkVisibility({visibilityProperty:true,opacityProperty:true})&&!e.closest('[hidden],[inert]'));
 const bad=controls.filter(e=>{const r=e.getBoundingClientRect();return r.left < -1||r.right>document.documentElement.clientWidth+1});
 return {width:innerWidth,height:innerHeight,outerWidth,outerHeight,dpr:devicePixelRatio,scale:visualViewport.scale,
         overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,
         marker:!!marker,title:document.title.includes('R3'),controls:controls.length,bounds:bad.length};
};
async function run(){
 const b=await firefox.launch({headless:true,firefoxUserPrefs:{'toolkit.zoomManager.zoomValues':'.5,.8,1,1.25,1.5,2,3'}});
 const c=await b.newContext({viewport:null,offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,colorScheme:'dark'});
 try{
  data.version=b.version();
  await c.route('**/*',r=>urls.has(r.request().url().split(/[?#]/)[0])?r.continue():(data.unexpected++,r.abort()));
  await c.routeWebSocket('**/*',r=>{data.unexpected++;r.close()});
  const p=c.pages()[0]||await c.newPage();
  p.on('pageerror',()=>data.unexpected++);
  for(const file of trial?files.slice(0,1):files){
   await p.goto(pathToFileURL(paths[file]).href);
   await p.waitForSelector('#theme');
   await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
   for(const factor of [1,1.25,1.5,2]){
    await p.keyboard.press(factor===1?'Control+0':'Control+=');
    await p.waitForTimeout(180);
    data.rows.push({file,factor,...await p.evaluate(measure)});
   }
  }
 }finally{
  await c.close();await b.close();
 }
}
(async()=>{
 try{
  await run();
 }finally{fs.writeFileSync(output,JSON.stringify(data)+'\n',{flag:'wx'})}
 console.log(data.version,data.rows.length,data.unexpected,data.rows.filter(r=>r.file==='index.html'));
})().catch(e=>{console.error(e.name,e.message.split("file:")[0].slice(0,130));process.exitCode=1});
