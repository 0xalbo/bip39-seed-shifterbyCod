// Real elapsed EX-ENTRY-MANUAL. Local disposable cases. Clipboard requests stay in memory.
'use strict';
const pw=require('playwright'),path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto'),url=require('node:url');
const [root,output]=process.argv.slice(2);
if(!root||!output||fs.existsSync(output))throw Error('Supply root and fresh output path');
(async()=>{
 const b=await pw.chromium.launch({headless:true});
 const report={engine:'chromium',version:b.version(),clock:'real elapsed, performance.now milliseconds',blocked:0,errors:0,rows:[]};
 const save=()=>fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
 async function pair(edition,form){
  const file=path.resolve(root,edition,'release',form+'.html'),uri=url.pathToFileURL(file).href;
  const digest=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  const c=await b.newContext({offline:true,permissions:[],serviceWorkers:'block',acceptDownloads:false});
  await c.route('**/*',r=>r.request().url()===uri?r.continue():(report.blocked++,r.abort()));
  await c.routeWebSocket('**/*',s=>{report.blocked++;s.close()});
  await c.addInitScript(()=>{
   Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((_,reject)=>window.deny=()=>reject(Error('mock')))}});
   for(const k of ['usb','hid','serial','bluetooth','mediaDevices'])Object.defineProperty(navigator,k,{value:undefined});
  });
  const p=await c.newPage();p.setDefaultTimeout(30000);p.on('pageerror',()=>report.errors++);
  const a=id=>p.locator('#'+id),click=id=>a(id).click();
  try{
   for(const method of ['physical','hybrid']){
    await p.goto(uri);await click('create');if(await a('agree').isVisible()){await a('agree').check();await click('enter');}
    await a('length').selectOption('128');await a('method').selectOption(method);
    await a('empty').check();await a('review').check();await click('begin');await a('first').waitFor();
    for(const field of ['first','second']){
     const item={edition,form,digest,method,field};report.rows.push(item);
     try{
      await a('first').fill('');await a('second').fill('');
      await a(field).fill('1234564326513'.repeat(5).slice(0,55));
      const trace=await p.evaluate(async field=>{
       const id=k=>document.getElementById(k), sleep=ms=>new Promise(resolve=>setTimeout(resolve,Math.max(0,ms)));
       const result=id('dice-review-panel'),trigger=id('review-'+field);
       const started=performance.now(), elapsed=()=>Math.round(performance.now()-started);
       const observed={};
       trigger.click();
       const preview=result.querySelector('.roll-value');
       observed.review=!!preview?.getClientRects().length;
       const stop=new MutationObserver(()=>{if(result.hidden&&!observed.retiredMs)observed.retiredMs=elapsed()});
       stop.observe(result,{attributeFilter:['hidden']});
       try{
        id('copy-rolls').click();id('confirm-roll-copy').click();
        await sleep(10000-elapsed()); observed.deniedMs=elapsed();window.deny();
        await sleep(50);
        const fieldNode=result.querySelector('.roll-manual');
        observed.selected=!!fieldNode?.getClientRects().length&&fieldNode.value===id(field).value&&fieldNode.value.length===55&&fieldNode.selectionStart===0&&fieldNode.selectionEnd===55;
        await sleep(28000-elapsed());observed.beforeMs=elapsed();observed.visibleBefore=!!fieldNode?.getClientRects().length&&fieldNode.value.length===55;
        await sleep(31500-elapsed());observed.afterMs=elapsed();
        observed.clean=result.hidden&&!result.children.length&&!preview.textContent&&!fieldNode?.value&&!fieldNode?.selectionEnd&&id(field).type==='password'&&trigger.getAttribute('aria-expanded')==='false';
        observed.draftRetained=id(field).value.length===55;
        return observed;
       }finally{stop.disconnect()}
      },field);
      Object.assign(item,trace);
      item.pass=Boolean(trace.review&&trace.selected&&trace.beforeMs<30000&&trace.visibleBefore&&trace.retiredMs>=29990&&trace.retiredMs<=31500&&trace.afterMs>=31500&&trace.clean&&trace.draftRetained);
     }catch(e){item.failure=e.name;item.line=Number(e.stack.match(/manual-elapsed\.cjs:(\d+)/)?.[1]||0)}
     save();
    }
    await click('clear');
   }
  }finally{await c.close()}
 }
 try{
  const jobs=[];
  for(const edition of ['B2','B3','B4'])for(const form of ['expert','workbench'])jobs.push(pair(edition,form));
  const outcomes=await Promise.allSettled(jobs);
  report.interruptions=outcomes.filter(r=>r.status==='rejected').length;
 }finally{await b.close();save()}
 const done=report.rows.filter(r=>r.pass).length;
 console.log(report.engine,report.rows.length,done,report.interruptions);
 if(done!==24||report.blocked||report.errors||report.interruptions)throw Error('check');
})().catch(e=>{console.log(e.name);process.exitCode=1});
