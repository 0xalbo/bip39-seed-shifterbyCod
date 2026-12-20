import {chromium,webkit,firefox} from 'playwright';
import QR from 'qrcode-generator';
import {fixture,contracts,call} from './fixture.mjs';
import {pathToFileURL} from 'node:url';
import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const file=pathToFileURL('dist/Seed-Shifter-Broadcast.html').href;
const sample=fixture(), main=fixture({chain:1,type:0}), token=fixture({chain:1,to:contracts.USDC,gas:68000n,value:0n,input:call()});
async function run(name,engine){
 const b=await engine.launch({headless:true});
 const results={name,version:b.version(),probes:[],unexpected:0,pageErrors:0,csp:0};
 let stage='start';
 try{
  const c=await b.newContext({offline:name!=='WebKit',serviceWorkers:'block',permissions:[],acceptDownloads:false,viewport:{width:1280,height:900}});
  await c.route('**/*',r=>r.request().url()===file?r.continue():(results.unexpected++,r.abort()));
  await c.routeWebSocket('**/*',s=>{results.unexpected++;s.close()});
  // A local function replaces fetch before the application script loads.
  await c.addInitScript(()=>{
   window.calls=[];window.mode='wrong';
   Object.defineProperty(window,'fetch',{value:async(url,args)=>{
    const {method,id,params}=JSON.parse(args.body);
    window.calls.push({method,id,url,params});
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
  const width=async(w,s)=>{
   await p.setViewportSize({width:w,height:815});
   test(s+' fits '+w, await p.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1));
  };
  await p.goto(file);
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
  test('mainnet locked',await $('send').isDisabled());await $('keyword').fill('MAINNET');test('explicit mainnet',await $('send').isEnabled());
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
   await $('raw').fill(f.rawTransaction);await click('review');await $('checked').check();await click('proceed');
   if(chain==='0x1')await $('keyword').fill('MAINNET');
   test(mode+' waits for last action',await calls()===0);
   await p.evaluate(()=>{const button=document.getElementById('send');button.click();button.click()});
   await $('again').waitFor();
   test(mode+' status',await text('title')===outcome && await text('out-hash')===f.tx.hash);
   test(mode+' reviewed bytes only',await p.evaluate(([expected,count])=>window.calls.length===count && window.calls[0].method==='eth_chainId' &&
     (count===1 || (window.calls[1].method==='eth_sendRawTransaction' && window.calls[1].params[0]===expected)),[f.rawTransaction,mode==='wrong'?1:2]));
   await click('again');
  }
  test('no external traffic',results.unexpected===0);test('no browser errors',results.pageErrors===0 && results.csp===0);
  console.log(name,results.probes.length,'passed');return results;
 }catch(e){ console.log(name,stage,e.name,results.probes.length,results.pageErrors);throw new Error('Local browser assertion failed'); }
 finally{await b.close();}
}
const engines={Chromium:chromium,WebKit:webkit,Firefox:firefox};
const report=[];
for (const name of process.argv.slice(2)) report.push(await run(name,engines[name]));
if(!report.length)throw Error('Provide engine names');
writeFileSync('browser-'+process.argv.slice(2).join('-')+'.json',JSON.stringify(report,null,2)+'\n');
