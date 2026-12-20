// Compare an ordinary 30-second timeout and the affected B3 review in one event loop.
// Observe without patching any clock, scheduler, callback or browser visibility event.
'use strict';
const pw=require('playwright'),path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto'),url=require('node:url');
const [root,output]=process.argv.slice(2);
if(!root||!output||fs.existsSync(output))throw Error('Supply root and fresh output path');
(async()=>{
 const b=await pw.chromium.launch({headless:true});
 const file=path.resolve(root,'B3/release/workbench.html'),uri=url.pathToFileURL(file).href;
 const digest=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
 const report={engine:'chromium',version:b.version(),edition:'B3',form:'workbench',digest,method:'hybrid',field:'first',
  clock:'real elapsed, performance.now milliseconds',blocked:0,errors:0};
 try{
  const c=await b.newContext({offline:true,permissions:[],serviceWorkers:'block',acceptDownloads:false});
  await c.route('**/*',r=>r.request().url()===uri?r.continue():(report.blocked++,r.abort()));
  await c.routeWebSocket('**/*',s=>{report.blocked++;s.close()});
  await c.addInitScript(()=>{
   Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((_,reject)=>window.deny=()=>reject(Error('mock')))}});
   for(const k of ['usb','hid','serial','bluetooth','mediaDevices'])Object.defineProperty(navigator,k,{value:undefined});
  });
  const p=await c.newPage();p.setDefaultTimeout(30000);p.on('pageerror',()=>report.errors++);
  const a=id=>p.locator('#'+id),click=id=>a(id).click();
  await p.goto(uri);await click('create');if(await a('agree').isVisible()){await a('agree').check();await click('enter');}
  await a('length').selectOption('128');await a('method').selectOption('hybrid');
  await a('empty').check();await a('review').check();await click('begin');
  await a('first').fill('1234564326513'.repeat(5).slice(0,55));
  report.observation=await p.evaluate(async()=>{
   const id=k=>document.getElementById(k),sleep=ms=>new Promise(resolve=>setTimeout(resolve,Math.max(0,ms)));
   const result=id('dice-review-panel'),observed={};
   const started=performance.now(),elapsed=()=>Math.round(performance.now()-started);
   const stop=new MutationObserver(()=>{if(result.hidden&&!observed.retiredMs)observed.retiredMs=elapsed()});
   stop.observe(result,{attributeFilter:['hidden']});
   const mark=key=>setTimeout(()=>{observed[key]=elapsed()},30000);
   mark('beforeControlMs');
   id('review-first').click();
   mark('afterControlMs');
   observed.clickCostMs=elapsed();
   const preview=result.querySelector('.roll-value');
   observed.review=!!preview?.getClientRects().length;
   try{
    id('copy-rolls').click();id('confirm-roll-copy').click();
    await sleep(10000-elapsed()); observed.deniedMs=elapsed();window.deny();
    await sleep(50);
    const manual=result.querySelector('.roll-manual');
    observed.selected=!!manual?.getClientRects().length&&manual.value===id('first').value&&manual.value.length===55&&manual.selectionStart===0&&manual.selectionEnd===55;
    await sleep(28000-elapsed());observed.beforeMs=elapsed();observed.visibleBefore=!!manual?.getClientRects().length&&manual.value.length===55;
    await sleep(31500-elapsed());observed.afterMs=elapsed();
    observed.clean=result.hidden&&!result.children.length&&!preview.textContent&&!manual?.value&&!manual?.selectionEnd&&id('first').type==='password';
    return observed;
   }finally{stop.disconnect()}
  });
  await click('clear');await c.close();
 }finally{await b.close();fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n')}
 console.log(report.observation);
})().catch(e=>{console.log(e.name);process.exitCode=1});
