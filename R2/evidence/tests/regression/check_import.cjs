'use strict';
const chromium=require('playwright')[process.env.ENGINE||'chromium'],fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
const b=await chromium.launch({headless:true});
const rec='1234564326513'.repeat(5).slice(0,55);
for(const release of ['Flexible-Dice']){
let summary={release,engine:process.env.ENGINE||'chromium',platform:process.platform,version:b.version(),formChecks:[],external:0,errors:0};
for(const edition of ['B2','B3','B4'])for(const page of ['expert','workbench']){
 const uri=pathToFileURL(path.resolve('targets',release,edition,'release',page+'.html')).href;
 const c=await b.newContext({offline:true,acceptDownloads:false,permissions:[],serviceWorkers:'block'});
 await c.route('**/*',r=>{if(r.request().url()===uri) return r.continue();summary.external++;return r.abort()});
 const p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',()=>summary.errors++);
 const lengths=async()=>p.evaluate(()=>['first','second'].map(k=>document.getElementById(k).value.length));
 const row={edition,page,cases:[]};let stage='start';
 try{
 await p.goto(uri);await p.click('#create');
 if(await p.isVisible('#agree')){await p.check('#agree');await p.click('#enter')}
 await p.selectOption('#length','128');await p.selectOption('#method','physical');
 await p.check('#empty');await p.check('#review');await p.click('#begin');
 await p.fill('#second','123');row.unpaired={counts:await lengths(),claimedConfirmed:/confirmed/i.test(await p.locator('p.counter').first().innerText()),generateBlocked:await p.isDisabled('#generate')};
 for(const [kind,contents] of [['valid',rec],['invalid','7'],['valid-with-BOM','\ufeff'+rec],['over-size','1'.repeat(1048577)],['recovery',rec]]){
  stage=kind;
  await p.fill('#first',rec);await p.fill('#second',rec);
  const item={kind,before:await lengths(),enabled:await p.isEnabled('#generate')};
  await p.setInputFiles('#file',{name:'test.txt',mimeType:'text/plain',buffer:Buffer.from(contents,'utf8')});
  if(kind==='invalid'||kind==='over-size')await p.waitForFunction(()=>document.querySelector('#roll-import-status').textContent.includes('File rejected'));
  else await p.waitForFunction(()=>document.querySelector('#roll-import-status').hidden && !document.querySelector('#second').value);
  item.after=await lengths();item.matches=await p.locator('#first').evaluate((e,r)=>e.value===r,rec);
  item.alert=await p.locator('[role=alert]:visible').count()>0;
  item.canFinish=await p.isEnabled('#generate')||await p.isVisible('#generate-first')||await p.isVisible('#generate-mixed');
  row.cases.push(item)
 }
 await p.click('#clear');row.completed=true;
 }catch(e){row.failedAt=stage;row.error=e.name}
 finally{await c.close();summary.formChecks.push(row)}
}
fs.writeFileSync('import-'+release+'.json',JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(release,summary.formChecks.map(x=>[x.edition,x.page,x.completed||x.error,x.unpaired?.claimedConfirmed,x.cases.map(i=>i.after[0]).join(',')]));
}
await b.close();
})().catch(e=>{console.error(e.name);process.exitCode=1})
