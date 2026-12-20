'use strict';
// Same clean profile over a browser restart. No secrets or runtime data other than an invalid marker.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const [root,out]=process.argv.slice(2);
const id='invalid-offline-only-117';
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'probe-local-'));
const report={platform:process.platform,rows:[],network:0,websockets:0,exceptions:0,clipboard:0,host:'unobserved'};
const pages=['B2','B3','B4'].flatMap(ed=>['workbench','expert','watch-only'].map(name=>ed+'/release/'+name+'.html'));
async function phase(pass){
 const ctx=await chromium.launchPersistentContext(profile,{offline:true,permissions:[],serviceWorkers:'block',acceptDownloads:false,headless:true});
 try {
  report.version=ctx.browser()?.version()||await ctx.pages()[0].evaluate(()=>navigator.userAgent.match(/Chrome\/([0-9.]+)/)?.[1]);
  const allowed=pages.map(x=>pathToFileURL(path.resolve(root,x)).href);
  await ctx.route('**/*',r=>allowed.includes(r.request().url().split('#')[0])?r.continue():(report.network++,r.abort()));
  await ctx.routeWebSocket('**/*',s=>{report.websockets++;s.close()});
  await ctx.exposeBinding('denyWrite',()=>{report.clipboard++;throw Error('Denied')});
  await ctx.addInitScript(()=>{Object.defineProperty(navigator,'clipboard',{value:{readText:()=>window.denyWrite(),writeText:()=>window.denyWrite()}})});
  const p=ctx.pages()[0];
  p.on('pageerror',()=>report.exceptions++);
  const clean=()=>p.evaluate(marker=>!location.href.includes(marker)&&!JSON.stringify(history.state??null).includes(marker)&&
    !document.body.innerText.includes(marker)&&[...document.querySelectorAll('textarea,input')].every(e=>!e.value.includes(marker)),id);
  for(const [i,file] of pages.entries()){
   const row={file,pass};report.rows.push(row);
   await p.goto(allowed[i]);await p.locator('#hide').waitFor();
   const watch=file.includes('watch-only');
   if(!watch)await p.click('#restore');
   const el=p.locator(watch?'#xpub':'#words');
   await el.waitFor();
   row.initial=await clean();
   if(pass===1){
    await el.fill(id);
    row.injected=await el.inputValue()===id;
    await p.click('#hide');await p.getByRole('button',{name:'Resume',exact:true}).click();
    await p.click('#clear');
    row.cleared=await clean();
    await p.reload();await p.locator('#hide').waitFor();row.reload=await clean();
   }
   row.local=await p.evaluate(()=>{try{return localStorage.length===0&&sessionStorage.length===0}catch(e){return e.name}});
   row.offline=await p.evaluate(()=>!navigator.onLine);
   row.passChecks=row.initial&&row.offline&&row.local===true&&(pass===2||row.injected&&row.cleared&&row.reload);
  }
 }finally{await ctx.close()}
}
(async()=>{
 try{
  await phase(1);await phase(2);
  assert(report.rows.length===18&&report.rows.every(r=>r.passChecks)&&!(report.network+report.websockets+report.exceptions+report.clipboard));
  console.log('Restart checks',report.rows.length);
 }catch(e){report.failure={type:e.name,line:e.stack?.match(/restart.cjs:(\d+)/)?.[1]};process.exitCode=1}
 finally{fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n',{flag:'wx'});fs.rmSync(profile,{recursive:true,force:true,maxRetries:3})}
})();
