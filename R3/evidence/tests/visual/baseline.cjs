const { chromium }=require('playwright');
const {pathToFileURL}=require('node:url');
const p=require('node:path'),fs=require('node:fs');
(async()=>{
const [root,out]=process.argv.slice(2),url=pathToFileURL(p.resolve(root)).href+'/';
const b=await chromium.launch({headless:true}),ctx=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false});
const results={version:b.version(),rows:[],unexpected:0};
await ctx.route('**/*',r=>r.request().url().startsWith(url)?r.continue():(results.unexpected++,r.abort()));
await ctx.routeWebSocket('**/*',r=>{results.unexpected++;r.close()});
try{
const pg=await ctx.newPage();
pg.on('pageerror',()=>results.unexpected++);
for(const file of ['index.html','B2/index.html','B3/index.html','B4/index.html','B2/release/expert.html','B3/release/workbench.html','B4/release/watch-only.html','B3/release/wallet-record.html']){
 await pg.setViewportSize({width:320,height:640});
 await pg.goto(url+file+'?theme=light');
 await pg.waitForSelector('#theme');
 const first=await pg.evaluate(()=>({
  versionMarker:Array.from(document.querySelectorAll('.version,.pf-edition,.cap')).some(e=>/\bR[23]\b/.test(e.innerText)&&e.offsetWidth>0),
  active:document.getElementById('theme').value,
  controlCount:document.querySelectorAll('button,a[href],select').length,
  transitions:[...document.querySelectorAll('button,.quiet,.control')].filter(e=>e.offsetWidth&&getComputedStyle(e).transitionDuration!=='0s').length,
  options:Array.from(document.getElementById('theme').options).map(e=>e.value)
 }));
 const samples=await pg.evaluate(async()=>{
   const sel=document.getElementById('theme');sel.value='dark';sel.dispatchEvent(new Event('change',{bubbles:true}));
   const rows=[];
   for(const delay of [0,40,65,150]){
     if(delay)await new Promise(r=>setTimeout(r,delay));
     const e=[...document.querySelectorAll('button,.quiet,.control')].find(e=>e.offsetWidth);
     rows.push({animated:document.getAnimations().filter(a=>a.transitionProperty).length,foreground:e&&getComputedStyle(e).color,background:e&&getComputedStyle(e).backgroundColor,canvas:getComputedStyle(document.body).backgroundColor})
   }return rows;
 });
 results.rows.push({file,first,samples});
}
fs.writeFileSync(out,JSON.stringify(results,null,2)+'\n',{flag:'wx'});
}finally{await b.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1})
