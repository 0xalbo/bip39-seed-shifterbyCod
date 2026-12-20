'use strict';
// Chromium headless browser transitions in a disposable profile. Only local file pages.
// Adapted from R2 visibility.cjs. CDP pipe is local, and no listening ports are opened.
const {spawn}=require('node:child_process'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{pathToFileURL}=require('node:url');
const [chrome,app,out,...pairs]=process.argv.slice(2);
if(!chrome||!app||!out||fs.existsSync(out))throw Error('CHROME APP_ROOT FRESH_JSON [ED/FORM ...]');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'disposable-digital-'));
const child=spawn(chrome,['--remote-debugging-pipe','--headless','--disable-background-networking','--disable-component-update','--disable-sync','--disable-extensions','--no-first-run','--no-default-browser-check','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','pipe','pipe','pipe']});
child.stderr.on('data',chunk=>{if(/sandbox|Namespace/i.test(String(chunk)))console.log('Chrome sandbox startup diagnostic')});
for(const stream of [child.stdio[3],child.stdio[4]])stream.on('error',()=>{});
let buf='',n=0,ended=false,pending=new Map();
const report={engine:'Chrome for Testing',events:{unexpected:0,exceptions:0,sockets:0},rows:[]};
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
function send(method,params={},sessionId){
 if(ended)return Promise.reject(Error('browser stopped'));
 return new Promise((resolve,reject)=>{
 const id=++n,t=setTimeout(()=>reject(Error('Timeout '+method)),12000);
 pending.set(id,m=>{clearTimeout(t);if(m.error)reject(Error('Error '+method));else resolve(m.result)});
 child.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')})
}
child.on('exit',()=>{ended=true;for(const fn of pending.values())fn({error:true})});
child.stdio[4].setEncoding('utf8').on('data',d=>{
 buf+=d;let k;while((k=buf.indexOf('\0'))>=0){
 const m=JSON.parse(buf.slice(0,k));buf=buf.slice(k+1);
 if(m.id){pending.get(m.id)?.(m);pending.delete(m.id)}
 else if(m.method==='Network.requestWillBeSent'&&!/^(file:|data:|blob:|about:)/.test(m.params.request.url))report.events.unexpected++;
 else if(m.method==='Runtime.exceptionThrown')report.events.exceptions++;
 else if(m.method==='Network.webSocketCreated')report.events.sockets++;
 }});
async function probe(pair){
 const [ed,form]=pair.split('/'),row={ed,form,observations:[]};report.rows.push(row);
 const {targetId}=await send('Target.createTarget',{url:'about:blank',newWindow:true});
 const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
 const act=(m,p)=>send(m,p,sessionId);
 const evalPage=async expression=>{
   const data=await act('Runtime.evaluate',{expression,returnByValue:true});
   if(data.exceptionDetails)throw Error('local expression');
   return data.result.value;
 };
 const wait=async q=>{for(let i=0;i<60;i++){if(await evalPage(q))return true;await sleep(50)}return false};
 try{
 const {windowId}=await send('Browser.getWindowForTarget',{targetId});
 await act('Network.enable');await act('Runtime.enable');await act('Network.emulateNetworkConditions',{offline:true,latency:0,uploadThroughput:0,downloadThroughput:0});
 await act('Page.navigate',{url:pathToFileURL(path.resolve(app,ed,'release',form+'.html')).href});
 row.loaded=await wait("!!document.querySelector('#create') && !document.hidden && !navigator.onLine");
 if(!row.loaded)return;
 row.start=await evalPage(`(()=>{
 const at=id=>document.getElementById(id),click=id=>at(id).click();
 const s=window.digitTest={events:[]};
 Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((yes,no)=>s.deny=no)}});
 click('create');if(at('agree')){click('agree');click('enter')}
 for(const [k,v]of [['length','128'],['method','digital']]){at(k).value=v;at(k).dispatchEvent(new Event('change',{bubbles:true}))}
 click('empty');click('review');click('begin');if(at('add-count'))at('add-count').value='55';click('batch');
 s.original=at('digital-record').textContent.replace(/\\s/g,'');s.click=click;
 s.privacy=()=>!document.querySelector('.roll-manual,#confirm-roll-copy,#cancel-roll-copy')&&
   ['digital-record','digital-face'].every(k=>!at(k).textContent&&at(k).hidden)&&
   (!s.old||!s.old.isConnected&&!s.old.value&&s.old.selectionStart===s.old.selectionEnd);
 document.addEventListener('visibilitychange',e=>{if(e.isTrusted)s.events.push(document.hidden)});
 s.main=()=>document.querySelector('main');
 return s.original.length===55;
 })()`);
 if(!row.start)return;
 for(const kind of ['tab','minimize'])for(const held of [false,true]){
  const obs={kind,held};row.observations.push(obs);
  const match=await evalPage(`(()=>{const s=digitTest;s.events=[];s.deny=null;s.old=null;
    if(document.getElementById('digital-record').hidden)s.click('review-digital');
    s.click('copy-digital');s.click('confirm-roll-copy');
    return !!s.deny&&document.getElementById('digital-record').textContent.replace(/\\s/g,'')===s.original;})()`);
  if (!held)await evalPage('void digitTest.deny()');
  obs.ready=match&&(held||await wait("!!(digitTest.old=document.querySelector('.roll-manual'))&&digitTest.old.value===digitTest.original"));
  let tab;
  if(kind==='tab'){
    tab=await send('Target.createTarget',{url:'about:blank'});await send('Target.activateTarget',tab);
  }else await send('Browser.setWindowBounds',{windowId,bounds:{windowState:'minimized'}});
  obs.away=await wait('document.hidden&&digitTest.events.includes(true)');
  obs.cover=await evalPage('digitTest.main().hidden&&digitTest.main().inert&&digitTest.privacy()');
  if(kind==='tab'){await send('Target.activateTarget',{targetId});await send('Target.closeTarget',tab)}
  else await send('Browser.setWindowBounds',{windowId,bounds:{windowState:'normal'}});
  obs.returned=await wait('!document.hidden&&!digitTest.main().hidden&&!digitTest.main().inert');
  if(held)await evalPage('void digitTest.deny()');
  await sleep(40);
  obs.events=await evalPage('digitTest.events');
  obs.retired=await evalPage('digitTest.privacy()');
  const {nodes}=await act('Accessibility.getFullAXTree');
  const values=nodes.filter(x=>!x.ignored).map(n=>[n.value?.value,n.name?.value,n.description?.value].join(' ')).join(' ');
  obs.privateAx=await evalPage('!'+JSON.stringify(values.replace(/\s/g,'')).replace(/\u2028/g,'\\u2028')+'.includes(digitTest.original)')&&!/digits for manual copy/.test(values);
  obs.status=!obs.ready?'FAIL':!obs.away||!obs.returned||obs.events.join()!=='true,false'?'BLOCKED':obs.cover&&obs.retired&&obs.privateAx?'PASS':'FAIL';
  if(obs.status!=='PASS')await evalPage("void window.dispatchEvent(new Event('blur'))");
 }
 row.offline=await evalPage('!navigator.onLine');await evalPage("void digitTest.click('clear')");row.complete=true;
 }finally{await send('Target.closeTarget',{targetId});console.log(pair,row.loaded,row.start,row.observations.map(x=>x.status))}
}
(async()=>{
 try{
  report.version=(await send('Browser.getVersion')).product;
  for(const pair of pairs.length?pairs:['B2','B3','B4'].flatMap(ed=>[ed+'/expert',ed+'/workbench']))await probe(pair);
  if(Object.values(report.events).some(Boolean)||report.rows.some(r=>!r.complete||!r.offline||r.observations.some(o=>o.status==='FAIL')))process.exitCode=1;
 }finally{
  fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n',{flag:'wx'});
  if(!ended)await send('Browser.close').catch(()=>child.kill());
 }
})().catch(e=>{console.log(e.name);process.exitCode=1});
