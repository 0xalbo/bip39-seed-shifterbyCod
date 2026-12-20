// Offline control. No raw input or output recorded.
const pw=require('playwright'), fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const [root,engine,out]=process.argv.slice(2);
if(!out||fs.existsSync(out))throw new Error('Choose fresh result file');
const result={engine,external:0,errors:0,rows:[]};
const record=()=>fs.writeFileSync(out,JSON.stringify(result,null,1)+'\n',{flag:'wx'});
async function run(){
 const b=await pw[engine].launch({headless:true,timeout:18000});
 result.version=b.version();
 try{
 for(const ed of ['B2','B3','B4'])await Promise.all(['expert','workbench','watch-only'].map(async form=>{
 const row={ed,form,checks:[]};result.rows.push(row);
 const c=await b.newContext({offline:engine!=='webkit',permissions:[],acceptDownloads:false,serviceWorkers:'block'});
 const file=path.resolve(root,ed,'release',form+'.html'),url=pathToFileURL(file).href;
 row.sha256=require('node:crypto').createHash('sha256').update(fs.readFileSync(file)).digest('hex');
 await c.route('**/*',r=>r.request().url()===url?r.continue():(result.external++,r.abort()));
 await c.routeWebSocket('**/*',s=>{result.external++;s.close()});
 await c.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:undefined}));
 const p=await c.newPage();p.on('pageerror',()=>result.errors++);p.setDefaultTimeout(5000);
 const activate=s=>p.locator(s).press('Enter'),key=k=>p.keyboard.press(k),focus=s=>p.locator(s).focus();
 const checkpoint=()=>p.evaluate(()=>{
  const d=document.activeElement;
  return {body:d===document.body,named:!!d?.matches('button')&&!!d.textContent?.trim(),header:d?.id==='hide',usable:!!d?.getClientRects().length&&!d.closest('[hidden],[inert],:disabled')&&d.tabIndex>=0};
 });
 async function resume(s){
   const modal=p.locator('dialog[aria-label="Screen hidden"][open]');
   await modal.waitFor();
   const check={s,initial:await modal.evaluate(m=>m.querySelector('button')===document.activeElement)};
   row.checks.push(check);
   await key('Enter');await modal.waitFor({state:'hidden'});
   const start=Date.now();
   for (const delay of [0,500,1250]){
     await p.waitForTimeout(Math.max(0,start+delay-Date.now()));
     check['t'+delay]={...await checkpoint(),ms:Date.now()-start};
   }
 }
 try{
 await p.goto(url);
 if(form!=='watch-only'){
   await activate('#legacy');
   await p.getByRole('button',{name:'Reveal result',exact:true}).press('Enter');
   await activate('#legacy-output details summary');await activate('#legacy-output details button');
   await activate('#qr-modal button.primary');await p.locator('#qr-modal canvas').waitFor();
   await key('Tab');
   if(!await p.locator('#qr-modal').evaluate(m=>document.activeElement===m.querySelectorAll('button')[1]))await focus('#qr-modal button:nth-of-type(2)');
   await key('Enter');await resume('legacy');
   await activate('#clear');await activate('#restore');
 }
 await focus(form==='watch-only'?'#xpub':'#words');await key('Escape');await resume('input');
 await activate('#hide');await resume('header');row.complete=true;
 }catch(e){row.interrupted={type:e.name,line:+(e.stack?.match(/probe.cjs:(\d+)/)?.[1]||0)}}
 finally{await c.close()}
 }));
 }finally{await b.close();}
}
run().catch(e=>{result.issue=e.name;process.exitCode=1}).finally(()=>{record();console.log(engine,result.rows.length,result.rows.filter(r=>!r.complete).length,result.issue||'')});
