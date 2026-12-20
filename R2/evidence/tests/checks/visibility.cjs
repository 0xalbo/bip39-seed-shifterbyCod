'use strict';
// Real tab control in a disposable Chrome for Testing process. Use a local pipe, no listening ports or focus emulation.
const {spawn}=require('node:child_process'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{pathToFileURL}=require('node:url');
const [chrome,app,out]=process.argv.slice(2),profile=fs.mkdtempSync(path.join(os.tmpdir(),'disposable-'));
const child=spawn(chrome,['--remote-debugging-pipe','--headless','--disable-background-networking','--disable-component-update','--disable-sync','--disable-extensions','--no-first-run','--no-default-browser-check','--no-sandbox','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe']});
let buf='',n=0,pending=new Map();
const report={engine:'Chrome for Testing',events:{unexpected:0,exceptions:0,sockets:0},rows:[]};
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms));
function send(method,params={},sessionId){
 return new Promise((resolve,reject)=>{
 const id=++n,t=setTimeout(()=>reject(Error('Timeout '+method)),12000);
 pending.set(id,m=>{clearTimeout(t);if(m.error)reject(Error('Error '+method));else resolve(m.result)});
 child.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')})
}
child.stdio[4].setEncoding('utf8').on('data',d=>{
 buf+=d;let k;while((k=buf.indexOf('\0'))>=0){
 const m=JSON.parse(buf.slice(0,k));buf=buf.slice(k+1);
 if(m.id){pending.get(m.id)?.(m);pending.delete(m.id)}
 else if(m.method==='Network.requestWillBeSent'&&!/^(file:|data:|blob:|about:)/.test(m.params.request.url))report.events.unexpected++;
 else if(m.method==='Runtime.exceptionThrown')report.events.exceptions++;
 else if(m.method==='Network.webSocketCreated')report.events.sockets++;
 }});
(async()=>{try{
 report.version=(await send('Browser.getVersion')).product;
 for(const ed of ['B2','B3','B4'])for(const form of ['expert','workbench'])for(const mode of ['legacy','split','digital']){
 const row={ed,form,mode};report.rows.push(row);
 const {targetId}=await send('Target.createTarget',{url:'about:blank'});
 const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
 const act=(m,p)=>send(m,p,sessionId);
 const evalPage=async expression=>(await act('Runtime.evaluate',{expression,returnByValue:true})).result.value;
 const wait=async q=>{for(let i=0;i<100;i++){if(await evalPage(q))return true;await sleep(50)}return false};
 await act('Network.enable');await act('Runtime.enable');await act('Network.emulateNetworkConditions',{offline:true,latency:0,uploadThroughput:0,downloadThroughput:0});
 await act('Page.navigate',{url:pathToFileURL(path.resolve(app,ed,'release',form+'.html')).href});
 row.loaded=await wait("!!document.querySelector('#legacy') && !document.hidden && !navigator.onLine");
 if(!row.loaded)break;
 const click=id=>evalPage("document.querySelector('#"+id+"').click()");
 const ready=id=>wait("!!document.querySelector('#"+id+"')");
 const byName=s=>evalPage("[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='"+s+"').click()");
 if(mode==='legacy'){
  await click('legacy');await byName('Reveal result');
  row.revealed=await wait("!!document.querySelector('#legacy-output > *')");
 }else if(mode==='split'){
  await click('split');
  row.revealed=await evalPage("(()=>{const f=document.querySelector('#original');f.value='abandon '.repeat(11)+'about';f.dispatchEvent(new Event('input',{bubbles:true}));return !!f.getClientRects().length})()");
 }else{
  await click('create');
  if(await evalPage("!!document.querySelector('#agree')")){await click('agree');await click('enter')}
  await ready('method');
  for(let [name,val] of [['length','128'],['method','digital']])await evalPage("(()=>{let m=document.querySelector('#"+name+"');m.value='"+val+"';m.dispatchEvent(new Event('change',{bubbles:true}))})()");
  await click('empty');await click('review');await click('begin');await ready('batch');
  await byName('Roll once');row.revealed=await wait("!!document.querySelector('code.rolls')?.textContent");
 }
 await evalPage("window.away=false;document.addEventListener('visibilitychange',()=>{if(document.hidden) window.away=true})");
 const tab=await send('Target.createTarget',{url:'about:blank'});await send('Target.activateTarget',tab);
 row.hidden=await wait('window.away && document.hidden');row.covered=await wait("document.querySelector('main').hidden && document.querySelector('main').inert");
 await send('Target.activateTarget',{targetId});await send('Target.closeTarget',tab);
 row.restored=await wait("!document.hidden && !document.querySelector('main').hidden && !document.querySelector('main').inert");
 const test={legacy:"!!document.querySelector('#show-legacy-draft')&&!document.querySelector('#legacy-output > *')",
 split:"!!document.querySelector('#show-original')?.getClientRects().length&&!document.querySelector('#original').getClientRects().length&&document.querySelector('#original').value==='abandon '.repeat(11)+'about'",
 digital:"['code.rolls','.die'].every(s=>{const n=document.querySelector(s);return !!n&&!n.getClientRects().length&&!n.textContent})&&document.querySelector('#review-digital')?.getAttribute('aria-expanded')==='false'"};
 row.masked=await wait(test[mode]);
 await send('Target.closeTarget',{targetId}); if(!row.hidden||!row.covered)break;
 }
}finally{
 fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n',{flag:'wx'});
 await send('Browser.close').catch(()=>child.kill());
}
})().catch(e=>{console.error(e.name);process.exitCode=1});
child.on('exit',()=>fs.rmSync(profile,{recursive:true,force:true,maxRetries:3}));
