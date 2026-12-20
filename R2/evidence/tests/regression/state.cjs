'use strict';
const chromium=require('playwright')[process.env.ENGINE||'chromium'],fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
const b=await chromium.launch({headless:true});
const sample='1234564326513'.repeat(5).slice(0,55);
for(const release of ['Flexible-Dice']){
const report={release,engine:process.env.ENGINE||'chromium',platform:process.platform,version:b.version(),rows:[],external:0,errors:0};
for(const edition of ['B2','B3','B4'])for(const page of ['expert','workbench']){
 const uri=pathToFileURL(path.resolve('targets',release,edition,'release',page+'.html')).href;
 const c=await b.newContext({offline:true,acceptDownloads:false,permissions:[],serviceWorkers:'block',viewport:{width:320,height:720}});
 await c.route('**/*',r=>{if(r.request().url()===uri)return r.continue();report.external++;return r.abort()});
 const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',()=>report.errors++);
 const row={edition,page,layout:{}};
 async function view(name){
  row.layout[name]=await p.evaluate(async()=>{await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return {width:innerWidth,scroll:document.documentElement.scrollWidth,unlabeledControls:[...document.querySelectorAll('select,input,textarea')].filter(e=>e.getClientRects().length&&!e.labels?.length&&!e.hasAttribute('aria-label')&&!e.hasAttribute('aria-labelledby')&&!e.title).length}});
 }
 let phase='open';
 try{
 await p.goto(uri);
 await p.evaluate(()=>{
  let saved=File.prototype.arrayBuffer;
  File.prototype.arrayBuffer=async function(...args){
   if(this.name==='delay.txt') await new Promise(done=>window.testUnlock=done);
   return saved.apply(this,args)
  }
 });
 async function creation(collect){
  await p.click('#create');
  if(await p.isVisible('#agree')){await p.check('#agree');await p.click('#enter')}
  await p.selectOption('#length','128');await p.selectOption('#method','physical');
  if(collect)await view('create');
  await p.check('#empty');await p.check('#review');await p.click('#begin');
  if(collect)await view('entry');
 }
 const delay=async()=>{await p.setInputFiles('#file',{name:'delay.txt',mimeType:'text/plain',buffer:Buffer.from(sample,'utf8')});await p.waitForFunction(()=>typeof window.testUnlock==='function')};
 const unblock=async()=>{await p.evaluate(()=>{window.testUnlock();delete window.testUnlock});await p.waitForTimeout(200)};
 await creation(true);phase='edit';
 await delay();
 await p.fill('#first','321');await unblock();
 row.editPreserved=await p.inputValue('#first')==='321';
 phase='clear';await delay();await p.click('#clear');await creation(false);await unblock();
 row.freshEntryClean=await p.inputValue('#first')===''&&await p.inputValue('#second')===''&&await p.isDisabled('#generate');
 phase='restore';await p.click('#clear');await p.click('#restore');await view('restore');
 await p.click('#clear');await p.click('#legacy');await view('legacy');
 row.complete=true;
 }catch(e){row.failedAt=phase;row.error=e.name}
 finally{await c.close();report.rows.push(row)}
}
fs.writeFileSync('state-'+release+'.json',JSON.stringify(report,null,2)+'\n');
console.log(release,report.rows.map(r=>[r.edition,r.page,r.editPreserved,r.freshEntryClean,r.failedAt||'ok',Object.values(r.layout).map(l=>[l.scroll,l.unlabeledControls].join('/')).join(',')]));
}
await b.close();
})().catch(e=>{console.error(e.name);process.exitCode=1})
