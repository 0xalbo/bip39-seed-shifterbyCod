'use strict';
// Isolated browser tab changes and Chromium browser-window minimization. No OS changes.
const fs=require('node:fs'),pw=require('playwright'),path=require('node:path'),{pathToFileURL}=require('node:url');
const [app,engine,phase,out,...pairs]=process.argv.slice(2);
if(!app||!pw[engine]||!out||fs.existsSync(out))throw Error('APP_ROOT ENGINE PHASE NEW_JSON');
const report={engine,phase,host:process.platform,rows:[],external:0,exceptions:0};
const save=()=>fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
async function test(browser,pair){
 const [ed,form]=pair.split('/'),r={ed,form,observations:[]};report.rows.push(r);
 const full=engine==='chromium';
 const c=await browser.newContext({offline:engine!=='webkit',serviceWorkers:'block',permissions:[],acceptDownloads:false,reducedMotion:'reduce'});
 const url=pathToFileURL(path.resolve(app,ed,'release',form+'.html')).href;
 await c.route('**/*',q=>q.request().url()===url?q.continue():(report.external++,q.abort()));
 await c.routeWebSocket('**/*',s=>{report.external++;s.close()});
 const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',()=>report.exceptions++);
 const click=id=>p.click('#'+id);
 let cd,windowId;
 try{
  r.stage='load';
  if(full){
   cd=await c.newCDPSession(p);await cd.send('Emulation.setFocusEmulationEnabled',{enabled:false});
   await cd.send('Network.emulateNetworkConditions',{offline:true,latency:0,uploadThroughput:0,downloadThroughput:0});
   windowId=(await cd.send('Browser.getWindowForTarget')).windowId;
  }
  await p.goto(url);await click('create');
  if(await p.isVisible('#agree')){await p.check('#agree');await click('enter')}
  await p.selectOption('#length','128');await p.selectOption('#method','digital');
  await p.check('#empty');await p.check('#review');await click('begin');
  if(ed==='B4'&&form==='expert')await p.fill('#add-count','55');
  await click('batch');
  await p.evaluate(()=>{
   const s=window.probe={observed:[],expected:document.getElementById('digital-record').textContent.replace(/\s/g,'')};
   Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((yes,no)=>s.deny=no)}});
   document.addEventListener('visibilitychange',e=>{if(e.isTrusted)s.observed.push(document.hidden)});
   s.masked=()=>!document.querySelector('.roll-manual,#confirm-roll-copy')&&
    ['digital-face','digital-record'].every(id=>{const el=document.getElementById(id);return el.hidden&&!el.textContent})&&
    (!s.field||!s.field.value&&!s.field.isConnected&&s.field.selectionStart===s.field.selectionEnd);
  });
  for(const kind of full?['tab','minimize']:['tab'])for(const held of [false,true]){
   r.stage=kind;
   const obs={kind,held};r.observations.push(obs);
   if(await p.isHidden('#digital-record'))await click('review-digital');
   await click('copy-digital');await click('confirm-roll-copy');
   if(!held){await p.evaluate(()=>{window.probe.deny()});await p.waitForSelector('.roll-manual')}
   obs.ready=await p.evaluate(held=>{
     const s=window.probe;s.observed=[];s.field=document.querySelector('.roll-manual');return !!s.deny&&s.expected.length===55&&(held?!s.field:s.field?.value===s.expected);
   },held);
   let next;
   if(kind==='tab'){next=await c.newPage();await next.bringToFront()}
   else await cd.send('Browser.setWindowBounds',{windowId,bounds:{windowState:'minimized'}});
   await p.waitForTimeout(350);
   const away=await p.evaluate(()=>{
     const main=document.querySelector('main');
     return {hidden:document.hidden,protected:main.hidden&&main.inert&&window.probe.masked()};
   });
   if(kind==='tab'){await p.bringToFront();await next.close()}
   else await cd.send('Browser.setWindowBounds',{windowId,bounds:{windowState:'normal'}});
   await p.waitForTimeout(260);
   if(held)await p.evaluate(()=>{window.probe.deny()});
   const after=await p.evaluate(()=>{
    const s=window.probe;
    return {visible:!document.hidden,events:s.observed,retired:s.masked(),offline:!navigator.onLine};
   });
   const ax=await p.locator('body').ariaSnapshot();
   const privateAx=await p.evaluate(x=>!x.replace(/\s/g,'').includes(window.probe.expected)&&!/digits for manual copy/.test(x),ax);
   Object.assign(obs,{away,after,privateAx});
   obs.status=!obs.ready?'FAIL':!away.hidden||!after.visible||after.events.join()!=='true,false'?'BLOCKED':away.protected&&after.retired&&privateAx?'PASS':'FAIL';
   if (obs.status!=='PASS'){
    // An emulated foreground page cannot demonstrate native transitions.
    // Exercise the existing blur handler separately, never count it as tab coverage.
    await p.evaluate(()=>window.dispatchEvent(new Event('blur')));
    obs.syntheticBlur=await p.evaluate(()=>window.probe.masked());
   }
  }
  await click('clear');r.complete=true;delete r.stage;
 }catch(e){r.error=e.name;r.line=Number(e.stack?.match(/tabs.cjs:(\d+)/)?.[1])||0}
 finally{await c.close();save();console.log(engine,pair,r.stage||'done',r.line||'',r.observations.map(o=>o.status))}
}
(async()=>{
 const b=await pw[engine].launch(engine==='chromium'?{channel:'chromium',headless:true}:{headless:true});report.version=b.version();
 try{for(const pair of pairs.length?pairs:['B2','B3','B4'].flatMap(ed=>[ed+'/expert',ed+'/workbench']))await test(b,pair)}
 finally{await b.close();save()}
 if(report.exceptions||report.external||report.rows.some(r=>!r.complete||r.observations.some(o=>o.status==='FAIL')))process.exitCode=1;
})().catch(e=>{console.log(e.name);process.exitCode=1});
