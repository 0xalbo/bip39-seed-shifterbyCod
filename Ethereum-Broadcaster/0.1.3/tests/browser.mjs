import {chromium,webkit,firefox} from 'playwright';
import QR from 'qrcode-generator';
import {fixture,contracts,call} from './fixture.mjs';
import {pathToFileURL} from 'node:url';
import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const file=pathToFileURL('dist/Seed-Shifter-Broadcast.html').href;
const sample=fixture(), main=fixture({chain:1,type:0}), token=fixture({chain:1,to:contracts.USDC,gas:68000n,value:0n,input:call()});
async function run(name,engine){
 // CHROMIUM=<path> uses an installed browser.
 const b=await engine.launch({headless:true,executablePath:name==='Chromium'&&process.env.CHROMIUM||undefined});
 const results={name,version:b.version(),probes:[],unexpected:0,pageErrors:0,csp:0};
 let stage='start';
 try{
  const c=await b.newContext({offline:name!=='WebKit',serviceWorkers:'block',permissions:[],acceptDownloads:false,viewport:{width:1280,height:900}});
  await c.route('**/*',r=>r.request().url()===file?r.continue():(results.unexpected++,r.abort()));
  await c.routeWebSocket('**/*',s=>{results.unexpected++;s.close()});
  // A local function replaces fetch before the application script loads.
  await c.addInitScript(()=>{
   window.calls=[];window.mode='wrong';window.away=false;window.denied=0;
   // Only the two fixed hosts are answered, and only by this function. Anything else is an error.
   const hosts=['https://ethereum-rpc.publicnode.com','https://ethereum-sepolia-rpc.publicnode.com'];
   Object.defineProperty(document,'hidden',{get:()=>window.away});
   for(const name of ['XMLHttpRequest','WebSocket','EventSource','Worker','SharedWorker'])window[name]=class{constructor(){window.denied++;throw Error('denied')}};
   navigator.sendBeacon=()=>{window.denied++;return false};
   Object.defineProperty(window,'fetch',{value:async(url,args)=>{
    const {method,id,params}=JSON.parse(args.body);
    if(!hosts.includes(url)||!['eth_chainId','eth_sendRawTransaction'].includes(method)){window.denied++;throw Error('denied')}
    window.calls.push({method,id,url,params});
    if(window.hold===method)await new Promise(go=>{window.release=go});
    const result=method==='eth_chainId'?(window.mode==='wrong'?'0x9':window.chain):window.mode==='bad'?'0x01':window.expected;
    await new Promise(resolve=>setTimeout(resolve,60));
    return Response.json({id,result,jsonrpc:'2.0'});
   }});
  });
  const p=await c.newPage();p.setDefaultTimeout(4500);
  p.on('pageerror',()=>results.pageErrors++);p.on('console',m=>{if(m.type()==='error'&&/Content Security Policy|Refused to/i.test(m.text()))results.csp++;});
  p.on('download',d=>{results.unexpected++;d.cancel()});
  const $=id=>p.locator('#'+id),click=id=>$(id).click(),shown=id=>$(id).isVisible(),text=id=>$(id).textContent();
  const test=(label,ok)=>{assert(ok,label);results.probes.push(label)};
  const calls=()=>p.evaluate(()=>window.calls.length);
  // Submit opens after a short pause.
  const armed=()=>p.waitForFunction(()=>!document.getElementById('send').disabled);
  const width=async(w,s)=>{
   await p.setViewportSize({width:w,height:815});
   test(s+' fits '+w, await p.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1));
  };
  let asked=0,stay=true;p.on('dialog',d=>{asked++;return stay?d.dismiss():d.accept()});
  await p.goto(file);
  const idle='Local review · No network requests since this page was opened';
  test('status speaks only about this page',await text('status')===idle);
  test('status is announced',await p.getAttribute('#status','role')==='status');
  test('launch',await shown('start')&&!await shown('load-error'));
  for(const w of [320,390,768,1000,1360])await width(w,'Import');
  await click('theme');test('light',await p.getAttribute('html','data-theme')==='light');
  await click('help');test('help open',await shown('instructions'));await click('dismiss');await click('about');test('notices open',await shown('limitations'));await click('gotit');
  stage='demo';
  await click('example');test('simulation gates',await $('proceed').isDisabled());
  await $('checked').check();await click('proceed');test('modal',await shown('confirm'));
  await click('cancel');test('cancel',!await shown('confirm'));
  await click('proceed');await click('send');test('demo no network',await calls()===0 && await text('title')==='Practice complete');await click('again');
  stage='invalid';await $('raw').fill('UR:ETH-SIGNATURE/EXAMPLE');await click('review');
  test('refuse partial',await shown('feedback') && await $('raw').inputValue()==='');
  await $('file').setInputFiles({name:'unsigned.json',mimeType:'application/json',buffer:Buffer.from('{}')});
  await $('feedback').waitFor();test('invalid file',await shown('feedback') && await calls()===0);
  stage='signed JSON';
  await $('file').setInputFiles({name:'signedTransactionObject-mainnet.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(token))});
  await $('details').waitFor();
  test('json token',await text('amount')==='1.00001 USDC' && (await text('summary')).includes(token.tx.hash));
  for (const w of [320,390,768,1024,1280])await width(w,'Token review');
  await $('checked').check();await click('proceed');await width(320,'Confirmation');
  test('mainnet locked',await $('send').isDisabled());await $('keyword').fill('MAINNET');await armed();test('explicit mainnet',await $('send').isEnabled());
  await p.keyboard.press('Escape');await $('confirm').waitFor({state:'hidden'});await click('proceed');
  test('escape resets',await $('keyword').inputValue()==='' && await $('send').isDisabled());
  await click('cancel');await click('edit');
  test('edit invalidates',await $('raw').inputValue()==='' && !await $('checked').isChecked() && await calls()===0);
  stage='qr';
  await p.setViewportSize({width:1080,height:840});
  const qr=QR(0,'M');qr.addData(sample.rawTransaction,'Byte');qr.make();
  const n=qr.getModuleCount(),matrix=Array.from({length:n},(_,y)=>Array.from({length:n},(_,x)=>qr.isDark(y,x)));
  const png=await p.evaluate(data=>{
    const c=document.createElement('canvas');c.width=c.height=(data.length+8)*6;
    const d=c.getContext('2d');d.fillStyle='white';d.fillRect(0,0,c.width,c.height);d.fillStyle='black';
    data.forEach((row,y)=>row.forEach((dark,x)=>{if(dark)d.fillRect((x+4)*6,(y+4)*6,6,6)}));return c.toDataURL().split(',')[1];
  },matrix);
  await $('image').setInputFiles({name:'sample.png',mimeType:'image/png',buffer:Buffer.from(png,'base64')});
  await $('details').waitFor();test('signed QR', (await text('summary')).includes(sample.tx.hash) && await calls()===0);
  await click('edit');
  stage='stale file';
  await p.evaluate(()=>{const read=File.prototype.arrayBuffer;File.prototype.arrayBuffer=function(){
   File.prototype.arrayBuffer=read;return new Promise(done=>{window.releaseFile=async()=>done(await read.call(this))})}});
  await $('file').setInputFiles({name:'test.txt',mimeType:'text/plain',buffer:Buffer.from(sample.rawTransaction)});
  await $('raw').fill('changed');await p.evaluate(()=>window.releaseFile());await p.waitForTimeout(100);
  test('late import ignored',await shown('start') && await $('raw').inputValue()==='changed');await click('clear');
  for (const [mode,f,chain,outcome] of [['wrong',sample,'0xaa36a7','Network check failed'],['ok',sample,'0xaa36a7','Transaction submitted'],['bad',main,'0x1','Submission uncertain']]){
   stage='mock '+mode;
   await p.evaluate(([mode,chain,hash])=>{window.calls=[];window.chain=chain;window.mode=mode;window.expected=hash;},[mode,chain,f.tx.hash]);
   await $('raw').fill(f.rawTransaction);await click('review');
   if(mode!=='wrong')test(mode+' not tried before: no note',!await shown('repeat')&&await text('status')==='Local review · Nothing sent in this review');
   await $('checked').check();await click('proceed');
   if(chain==='0x1')await $('keyword').fill('MAINNET');
   test(mode+' waits for last action',await calls()===0);
   await armed();await p.evaluate(()=>{const button=document.getElementById('send');button.click();button.click()});
   await $('again').waitFor();
   test(mode+' status',await text('title')===outcome && await text('out-hash')===f.tx.hash);
   test(mode+' reviewed bytes only',await p.evaluate(([expected,count])=>window.calls.length===count && window.calls[0].method==='eth_chainId' &&
     (count===1 || (window.calls[1].method==='eth_sendRawTransaction' && window.calls[1].params[0]===expected)),[f.rawTransaction,mode==='wrong'?1:2]));
   if(mode==='bad'){await click('again');test('uncertain hash is not removed without a question',asked===1&&await text('out-hash')===f.tx.hash);stay=false;}
   await click('again');stay=true;
  }
  // SSF-23. A page in the background sends nothing.
  const ready=async()=>{await p.evaluate(([chain,hash])=>{window.calls=[];window.chain=chain;window.mode='ok';window.expected=hash;window.away=false;window.hold='';},['0xaa36a7',sample.tx.hash]);
   await $('raw').fill(sample.rawTransaction);await click('review');await $('checked').check();await click('proceed');await armed();};
  const press=()=>p.evaluate(()=>document.getElementById('send').click());
  stage='hidden click';await ready();await p.evaluate(()=>{window.away=true});await press();await p.waitForTimeout(150);
  test('click while hidden sends nothing',await calls()===0);
  test('click while hidden says so',await shown('confirm')&&await shown('sendnote')&&/Nothing was sent/.test(await text('sendnote')));
  await click('cancel');await click('proceed');test('note is gone after Cancel',!await shown('sendnote'));await armed();
  stage='hidden check';await p.evaluate(()=>{window.away=false;window.hold='eth_chainId'});await click('send');await p.waitForFunction(()=>window.release);
  await p.evaluate(()=>{window.away=true;window.hold='';window.release();window.release=null});await $('again').waitFor();
  test('hidden during the check: only the check was sent',await p.evaluate(()=>window.calls.map(c=>c.method).join())==='eth_chainId');
  test('hidden during the check: result says so',await text('title')==='Transfer not sent'&&/Signed bytes not sent/.test(await text('status'))&&await text('out-hash')===sample.tx.hash);
  await p.evaluate(()=>{window.away=false});await p.waitForTimeout(150);test('coming back sends nothing by itself',await calls()===1);
  await click('again');test('import cleared',await $('raw').inputValue()==='');
  // Going to the background once is enough, even if the page is back before the reply.
  const flip=on=>p.evaluate(on=>{window.away=on;document.dispatchEvent(new Event('visibilitychange'))},on);
  stage='back in time';await ready();await p.evaluate(()=>{window.hold='eth_chainId'});await click('send');await p.waitForFunction(()=>window.release);
  test('while checking: says nothing signed has left',/Signed bytes not sent/.test(await text('status'))&&await shown('stop'));
  await flip(true);await flip(false);await p.evaluate(()=>{window.hold='';window.release();window.release=null});await $('again').waitFor();await p.waitForTimeout(150);
  test('hidden and back before the reply: not sent',await text('title')==='Transfer not sent'&&/background/.test(await text('out-copy'))&&await calls()===1);
  await click('again');
  stage='stop';await ready();await p.evaluate(()=>{window.hold='eth_chainId'});await click('send');await p.waitForFunction(()=>window.release);
  await click('stop');await p.evaluate(()=>{window.hold='';window.release();window.release=null});await $('again').waitFor();await p.waitForTimeout(150);
  test('Stop: not sent',await text('title')==='Transfer not sent'&&/You stopped/.test(await text('out-copy'))&&!await shown('stop')&&await calls()===1);
  await click('again');
  stage='sending';await ready();await p.evaluate(()=>{window.hold='eth_sendRawTransaction'});await click('send');await p.waitForFunction(()=>window.release);
  test('while sending: no Stop button, says so',!await shown('stop')&&/no longer be stopped/.test(await text('out-copy'))&&await text('status')==='Signed transfer on its way');
  await flip(true);await flip(false);await p.evaluate(()=>{window.hold='';window.release();window.release=null});await $('again').waitFor();
  test('hidden while sending: true result',await text('title')==='Transaction submitted'&&await calls()===2);
  await click('again');await $('raw').fill(sample.rawTransaction);await click('review');
  test('same transfer again: says it was tried',await shown('repeat')&&/already tried/.test(await text('status')));
  // A double click on Continue must not reach Submit. Try many window and scroll positions.
  stage='double click';await click('edit');let hits=0,covered=0;
  for(const [w,h] of [[1366,768],[1280,720],[1536,730],[390,844],[1920,1080],[1024,600]]){
   await p.setViewportSize({width:w,height:h});await $('raw').fill(sample.rawTransaction);await click('review');await $('checked').check();
   for(const at of [.35,.5,.6,.75]){
    await p.evaluate(at=>{window.calls=[];window.mode='ok';window.hold='';const r=document.getElementById('proceed').getBoundingClientRect();scrollBy(0,r.top-innerHeight*at)},at);
    const r=await $('proceed').boundingBox();if(!r||r.y<0||r.y+r.height>h)continue;
    for(const x of [.2,.5,.8]){await p.mouse.dblclick(r.x+r.width*x,r.y+r.height/2,{delay:30});await p.waitForTimeout(60);
     covered+=await p.evaluate(([x,y])=>document.elementFromPoint(x,y)?.closest('#send')?1:0,[r.x+r.width*x,r.y+r.height/2]);
     hits+=await calls();if(await shown('confirm'))await click('cancel');else break;}
   }
   if(await shown('edit'))await click('edit');else await click('again');
  }
  test('double click sends nothing ('+covered+' positions with Submit under the pointer)',hits===0&&covered>0);
  stage='small window';for(const [w,h,f] of [[390,664,sample],[375,667,token],[1280,600,token],[320,568,token]]){
   await p.setViewportSize({width:w,height:h});await $('raw').fill(f.rawTransaction);await click('review');await $('checked').check();await click('proceed');
   test('confirmation starts at the top '+w+'x'+h,await p.evaluate(()=>{const d=document.getElementById('confirm'),t=document.getElementById('confirm-title');return d.scrollTop===0&&t.getBoundingClientRect().top>=d.getBoundingClientRect().top&&document.activeElement===t}));
   await click('cancel');await click('edit');}
  await p.setViewportSize({width:1080,height:840});
  // A phone photo of the signed QR, 12 megapixels.
  stage='photo';const jpg=await p.evaluate(async data=>{const c=document.createElement('canvas');c.width=4032;c.height=3024;const g=c.getContext('2d'),n=data.length,s=1500/(n+8);
   g.fillStyle='#765';g.fillRect(0,0,4032,3024);g.translate(1900,1500);g.rotate(.12);g.fillStyle='#f4f1ea';g.fillRect(-750,-750,1500,1500);g.fillStyle='#151515';
   data.forEach((row,y)=>row.forEach((dark,x)=>{if(dark)g.fillRect(-750+(x+4)*s,-750+(y+4)*s,s+.3,s+.3)}));return c.toDataURL('image/jpeg',.85).split(',')[1]},matrix);
  await $('image').setInputFiles({name:'photo.jpg',mimeType:'image/jpeg',buffer:Buffer.from(jpg,'base64')});await $('details').waitFor({timeout:15000});
  test('phone photo of the signed QR',(await text('summary')).includes(sample.tx.hash));await click('edit');
  // SSF-22. Leaving asks while the outcome is open. A reload makes no claim about earlier requests.
  stage='leave';const leave=async()=>{const n=asked;await p.evaluate(()=>location.reload()).catch(()=>{});await p.waitForTimeout(400);return asked-n;};
  await ready();await p.evaluate(()=>{window.hold='eth_sendRawTransaction'});await click('send');await p.waitForFunction(()=>window.release);
  test('leaving while the transfer is on its way asks',await leave()===1&&await text('title')==='Submitting transaction');
  await p.evaluate(()=>{window.mode='bad';window.hold='';window.release();window.release=null});await $('again').waitFor();
  test('uncertain result is shown',await text('title')==='Submission uncertain');
  test('leaving an uncertain result asks',await leave()===1&&await text('out-hash')===sample.tx.hash);
  stay=false;await click('again');test('no question after returning to import',await text('status')==='New review · Previous requests cannot be undone');
  stay=false;test('reload without an open result does not ask',await leave()===0);
  test('after a reload: no claim about earlier requests, nothing sent again',await text('status')===idle&&await calls()===0);
  test('nothing stored',await p.evaluate(()=>localStorage.length+sessionStorage.length+document.cookie.length)===0);
  test('no other network function used',await p.evaluate(()=>window.denied)===0);
  test('no external traffic',results.unexpected===0);test('no browser errors',results.pageErrors===0 && results.csp===0);
  console.log(name,results.probes.length,'passed');return results;
 }catch(e){ console.log(name,stage,String(e).slice(0,160),results.probes.length,results.pageErrors);throw new Error('Local browser assertion failed'); }
 finally{await b.close();}
}
const engines={Chromium:chromium,WebKit:webkit,Firefox:firefox};
const report=[];
for (const name of process.argv.slice(2)) report.push(await run(name,engines[name]));
if(!report.length)throw Error('Provide engine names');
writeFileSync('browser-'+process.argv.slice(2).join('-')+'.json',JSON.stringify(report,null,2)+'\n');
