'use strict';
// File sessions only. No external data, browser profile, download, camera or clipboard access.
const pw=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const [root,engine,dest]=process.argv.slice(2);
const pages=['index.html',...['B2','B3','B4'].flatMap(ed=>[ed+'/index.html',...['expert','workbench','watch-only','wallet-record','recovery-card'].map(t=>ed+'/release/'+t+'.html')])];
const report={engine,host:process.platform,hostDisconnected:'unverified',machineTraffic:'unobserved',externalAttempts:0,externalResponses:0,blocked:0,sockets:0,prompts:0,downloads:0,permissions:0,loggedCanary:0,exceptions:0,consoleErrors:0,rows:[]};
const marker='offline-probe-unused-731';
const save=()=>fs.writeFileSync(dest,JSON.stringify(report,null,1)+'\n');
(async()=>{
 const browser=await pw[engine].launch({channel:'chromium',args:['--disable-background-networking','--disable-component-update','--no-first-run']});report.version=browser.version();report.mode="Chrome for Testing";
 try{
 for(let file of pages){
  const pageUrl=pathToFileURL(path.resolve(root,file)).href;
  const safe=s=>['about:blank',pageUrl].includes(s.split(/[?#]/)[0])||/^(blob:|data:)/.test(s);
  const row={file,states:[],checks:{}};report.rows.push(row);
  for(let pass of [1,2]){
   const c=await browser.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false});
   c.on('request',req=>{if(!safe(req.url()))report.externalAttempts++});c.on('response',r=>{if(!safe(r.url()))report.externalResponses++});
   await c.route('**/*',r=>safe(r.request().url())?r.continue():(report.blocked++,r.abort()));
   await c.routeWebSocket('**/*',s=>{report.sockets++;s.close()});
   await c.exposeBinding('countPrompt',()=>report.permissions++);
   await c.addInitScript(()=>{
    const deny=async()=>{await window.countPrompt();throw new Error('Unavailable')};
    for(const k of ['usb','serial','hid','bluetooth','mediaDevices'])Object.defineProperty(navigator,k,{value:{requestDevice:deny,requestPort:deny,getUserMedia:deny}});
    Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((_,reject)=>{window.rejectWrite=()=>reject(new Error('Denied'))}),readText:deny}});
   });
   const p=await c.newPage();p.setDefaultTimeout(15000);
   p.on('console',m=>{if(m.text().includes(marker))report.loggedCanary++;if(m.type()==='error')report.consoleErrors++});
   p.on('pageerror',()=>report.exceptions++);p.on('dialog',d=>{report.prompts++;d.dismiss()});p.on('download',d=>{report.downloads++;d.cancel()});
   const sample=async label=>{
    const obs=await p.evaluate(async({label,marker})=>{
     async function value(fn){try{return await fn()}catch(e){return e.name||'unavailable'}}
     return {label,offline:!navigator.onLine,historyNull:history.state==null,
       clean:!location.href.includes(marker)&&!JSON.stringify(history.state)?.includes(marker),
       routesOnly:/^(|#(legacy|restore|create|explore|split|word-list|watch))$/.test(location.hash)&&!location.search,
       storage:await value(()=>localStorage.length+sessionStorage.length),cookies:await value(()=>Number(!!document.cookie)),
       databases:await value(async()=>(await indexedDB.databases()).length),caches:await value(async()=>(await caches.keys()).length),
       serviceWorkers:await value(async()=>(await navigator.serviceWorker.getRegistrations()).length)};
    },{label,marker});row.states.push(obs);
   };
   let stage='visit';
   try{
    await p.goto(pageUrl);await sample(pass===1?'initial':'fresh');
    const click=id=>p.locator('#'+id).click(),btn=name=>p.getByRole('button',{name,exact:true});
    const absent=()=>p.evaluate(m=>![...document.querySelectorAll('textarea,input')].some(x=>x.value.includes(m))&&!document.body.innerText.includes(m),marker);
    if(pass===2){row.checks.fresh=await absent();continue}
    if(/(expert|workbench)\.html$/.test(file)){
     stage='invalid';await click('restore');await p.fill('#words',marker);await sample('invalid');await click('clear');
     row.checks.clear=await absent();await sample('clear');
     stage='copy';await click('legacy');await p.locator('.legacy select').first().selectOption('disguise');
     await btn('Reveal result').click();await btn('Copy disguised words').click();await btn('Confirm copy').click();
     await p.waitForFunction(()=>!!window.rejectWrite);
     await click('clear');await p.evaluate(()=>window.rejectWrite());await p.waitForTimeout(100);
     row.checks.pendingCopy=await p.locator('#legacy-output,#legacy-manual-copy,#legacy-copy-warning').count()===0;
     stage='tab';await click('legacy');await btn('Reveal result').click();
     if(engine==='chromium'){
      const cdp=await c.newCDPSession(p);await cdp.send('Emulation.setFocusEmulationEnabled',{enabled:false});
      await cdp.send('Network.enable');
      await cdp.send('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
     }
     await p.evaluate(()=>{window.sawHidden=false;document.addEventListener('visibilitychange',()=>{if(document.hidden)window.sawHidden=true})});
     const tab=await c.newPage();await tab.bringToFront();await tab.waitForTimeout(350);await p.bringToFront();await tab.close();
     row.tabHidden=await p.evaluate(()=>window.sawHidden);
     if(!row.tabHidden){await click('hide')}
     row.checks.cover=await btn('Resume').isVisible();
     if(row.checks.cover)await btn('Resume').click();
     row.checks.noDraft=await p.isVisible('#show-legacy-draft')&&!await p.isVisible('.legacy textarea')&&await p.locator('#legacy-output > *').count()===0;
     await sample('return');await click('clear')
    }
    if(file.endsWith('/watch-only.html')){
     stage='watch';await btn('Load public BIP84 example').click();await click('derive');await p.locator('.address').first().waitFor();await sample('public');
     await p.fill('#xpub',marker);await click('derive');await p.locator('[role=alert]').first().waitFor();row.checks.invalid=await p.locator('[role=alert]').isVisible()&&await p.locator('.address').count()===0;
     await sample('invalid');await click('clear');row.checks.clear=await absent()
    }
    stage='reload';await c.setOffline(true);await p.reload();await sample('reload');row.checks.reload=await absent()
   }catch(e){row.failure={pass,stage,type:e.name,line:e.stack?.match(/network.cjs:(\d+)/)?.[1]}}
   finally{await c.close();save()}
  }
 }
 }finally{await browser.close();save()}
 const states=report.rows.flatMap(r=>r.states);
 console.log(engine,states.length,report.rows.filter(r=>r.failure||Object.values(r.checks).some(x=>!x)).map(r=>[r.file,r.failure,r.checks]),states.filter(s=>!s.offline||!s.clean||!s.historyNull||!s.routesOnly).length,report.rows.filter(x=>x.tabHidden).length);
})().catch(e=>{console.error(e.name);process.exitCode=1});
