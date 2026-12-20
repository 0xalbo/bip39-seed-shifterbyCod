'use strict';
// Public disposable test examples only. Test clipboard is never backed by the OS.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),pw=require('playwright');
const [app,engine,phase,file,...pages]=process.argv.slice(2);
if(!app||!pw[engine]||!['baseline','targeted','packaged'].includes(phase)||!file||fs.existsSync(file))throw Error('Expected APP_ROOT ENGINE PHASE FRESH_OUTPUT [B2/expert ...]');
const out={engine,phase,host:process.platform,rows:[],external:0,exceptions:0};
const save=()=>fs.writeFileSync(file,JSON.stringify(out,null,2)+'\n');
const wait=ms=>new Promise(done=>setTimeout(done,ms));
async function trial(browser,pair) {
 const [ed,form]=pair.split('/'),r={ed,form,checks:{},observations:[]};out.rows.push(r);
 const url=pathToFileURL(path.resolve(app,ed,'release',form+'.html')).href;
 r.sha256=require('node:crypto').createHash('sha256').update(fs.readFileSync(path.resolve(app,ed,'release',form+'.html'))).digest('hex');
 const c=await browser.newContext({permissions:[],reducedMotion:'reduce',acceptDownloads:false,serviceWorkers:'block',offline:engine!=='webkit'});
 await c.route('**/*',route=>route.request().url()===url?route.continue():(out.external++,route.abort()));
 await c.routeWebSocket('**/*',ws=>{out.external++;ws.close()});
 await c.addInitScript(()=>{
  const state=window.probe={time:0};
  Object.defineProperty(navigator,'clipboard',{value:{writeText(value){
    state.writeOk=value===document.getElementById('digital-record').textContent.replace(/\s/g,'')&&value.length===55;
    return new Promise((yes,no)=>{state.deny=no});
  }}});
 });
 const p=await c.newPage();p.setDefaultTimeout(22000);p.on('pageerror',()=>out.exceptions++);
 const click=id=>p.click('#'+id), named=name=>p.getByRole('button',{name,exact:true}).click();
 const check=(k,b)=>{r.checks[k]=!!b;};
 const cover=async()=>{await click('hide');await named('Resume')};
 function read(){
  const el=id=>document.getElementById(id),s=window.probe;
  const batch=el('digital-record'),face=el('digital-face'),field=document.querySelector('.roll-manual');
  return {ms:Math.round(performance.now()-s.time),masked:!batch.textContent&&batch.hidden&&!face.textContent&&face.hidden,
   visible:!!field?.value&&field.getClientRects().length>0,selected:!!field&&field.selectionEnd>field.selectionStart,
   matching:!!field&&field.value===s.expected,secondaryGone:!field&&!el('confirm-roll-copy')&&!el('cancel-roll-copy')&&el('dice-review-panel').hidden,
   detachedEmpty:!!s.field&&!s.field.value&&s.field.selectionEnd===s.field.selectionStart&& !s.field.isConnected,
   pageVisible:!document.hidden};
 }
 async function sample(label) {
  const v=await p.evaluate(read);
  const ax=await p.locator('body').ariaSnapshot();
  v.axManual=/digits for manual copy/i.test(ax);
  const match=await p.evaluate(s=>s.replace(/\s/g,'').includes(window.probe.expected),ax);
  v.axContainsBatch=match;
  const gone=v.masked&&!v.visible&&!v.selected&&!v.axManual&&!match&&v.secondaryGone&&v.detachedEmpty;
  r.observations.push({label,...v});
  check(label+'PageVisible',v.pageVisible);
  if(label==='29')check('29stillVisible',!v.masked&&v.visible&&v.matching&&v.axManual);
  else if(label!=='30')check(label+'Retired',gone);
 }
 try{
  r.stage='enter';await p.goto(url);await click('create');
  if(await p.isVisible('#agree')){await p.check('#agree');await click('enter')}
  await p.selectOption('#length','128');await p.selectOption('#method','digital');
  await p.check('#empty');await p.check('#review');await click('begin');
  if(ed==='B4'&&form==='expert')await p.fill('#add-count','55');
  await click('batch');await cover();
  r.stage='immediate';
  await click('review-digital');
  await p.evaluate(()=>{const s=window.probe;s.expected=document.getElementById('digital-record').textContent.replace(/\s/g,'');});
  await click('copy-digital');await click('confirm-roll-copy');
  check('write',await p.evaluate(()=>{const s=window.probe;s.deny();return s.writeOk}));
  await p.locator('.roll-manual').waitFor();
  check('manualCreated',await p.evaluate(()=>{const s=window.probe;s.field=document.querySelector('.roll-manual');return s.field.value===s.expected}));
  await click('review-digital');await sample('mask');
  await cover();r.stage='timed';
  await p.evaluate(()=>{
   const s=window.probe,el=id=>document.getElementById(id);
   const seen=new MutationObserver(()=>{
    const ms=Math.round(performance.now()-s.time),f=document.querySelector('.roll-manual');
    if(f&&!s.open){s.open=ms;s.field=f}
    if(s.open&&!f&&!s.closed)s.closed=ms;
    if(el('digital-record').hidden&&!s.masked)s.masked=ms;
   });
   s.stop=()=>seen.disconnect();
   seen.observe(document.querySelector('main'),{subtree:true,attributes:true,childList:true});
   s.deny=null;s.time=performance.now();
   el('review-digital').click();el('copy-digital').click();el('confirm-roll-copy').click();
   setTimeout(()=>{s.denied=Math.round(performance.now()-s.time);s.deny()},10000);
  });
  for(const t of [29,30,31,39,42]){
   await wait(Math.max(0,t*1000-await p.evaluate(()=>performance.now()-window.probe.time)));
   await sample(''+t);
  }
  r.timestamps=await p.evaluate(()=>{window.probe.stop(); const {denied,open,masked,closed}=window.probe;return {denied,open,masked,closed}});
  check('denied10s',r.timestamps.denied>=9900&&r.timestamps.denied<=11000);
  check('primaryBoundary',r.timestamps.masked>=29900&&r.timestamps.masked<=31000);
  check('sameRetirement',r.timestamps.masked===r.timestamps.closed);
  await click('review-digital');
  check('retained',await p.evaluate(()=>window.probe.expected===document.getElementById('digital-record').textContent.replace(/\s/g,'')));
  await click('clear');r.complete=true;delete r.stage;
 }catch(e){r.error=e.name;r.line=Number(e.stack?.match(/wall.cjs:(\d+)/)?.[1])||0}
 finally{await c.close();save();console.log(phase,ed,form,r.stage||'ok',Object.keys(r.checks).filter(k=>!r.checks[k]).join(' '))}
}
(async()=>{
 const browser=await pw[engine].launch({headless:true});out.version=browser.version();
 try{await Promise.all((pages.length?pages:['B2','B3','B4'].flatMap(ed=>[ed+'/expert',ed+'/workbench'])).map(pair=>trial(browser,pair)))}
 finally{await browser.close();save()}
 if(out.exceptions||out.external||out.rows.some(r=>!r.complete||Object.values(r.checks).some(x=>!x)))process.exitCode=1;
})().catch(e=>{console.log(e.name);process.exitCode=1});
