'use strict';
// SPLIT-02 isolated control. Public zero entropy examples only.
// No clipboard, camera, physical print, screenshots, raw material or traces.
const pw=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{spawnSync}=require('child_process');
const [root,engine,dest,probe]=process.argv.slice(2);
if(!root || !['chromium','firefox','webkit'].includes(engine)||!dest||fs.existsSync(dest))throw Error('Expected a new output file');
const decode = `from PIL import Image
import io,sys,zxingcpp
q=zxingcpp.read_barcode(Image.open(io.BytesIO(sys.stdin.buffer.read())))
if q:sys.stdout.buffer.write(q.bytes)`;
const results={engine,offlineEmulation:engine!=='webkit',networkPolicy:'only the tested local file, sockets denied',rows:[]};
async function run(browser,edition,form,length){
 const row={edition,form,length,referenceMatches:0,tests:{},pageErrors:0,requestsDenied:0,qrMatches:0,recoveries:0};
 results.rows.push(row);
 const context=await browser.newContext({offline:results.offlineEmulation,acceptDownloads:false,permissions:[],serviceWorkers:'block'});
 const url=pathToFileURL(path.resolve(root,edition,'release',form+'.html')).href;
 row.pageSha256=require('crypto').createHash('sha256').update(fs.readFileSync(new URL(url))).digest('hex');
 await context.route('**/*' ,r=>r.request().url().split('#')[0]===url?r.continue():(row.requestsDenied++,r.abort()));
 await context.routeWebSocket('**/*',w=>{row.requestsDenied++;return w.close()});
 const p=await context.newPage();p.on('pageerror',()=>row.pageErrors++);p.setDefaultTimeout(30000);
 const q=s=>p.locator(s), btn=name=>p.getByRole('button',{name,exact:true});
 const id=x=>q('#'+x), v=x=>id(x).isVisible(), val=x=>id(x).inputValue();
 // Under load Playwright Firefox did not consistently replace the selected
 // value. Verify fixture delivery before the first concealment observation.
 const f=async(x,t)=>{
  await id(x).evaluate((e,t)=>{
   if(e.disabled||!e.getClientRects().length)throw Error('inactive field');
   e.focus();e.value=t;e.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertText'}));
   e.dispatchEvent(new Event('change',{bubbles:true}));
   if(e.value!==t)throw Error('fixture delivery');
  },t);
 };
 const trigger=async locator=>{
  await locator.waitFor();
  await locator.evaluate(e=>{
   if(e.disabled||e.closest('[inert]')||!e.getClientRects().length)throw Error('inactive control');
   e.focus();e.click();
  });
 };
 const c=x=>trigger(id(x));
 let step='start', serial=0;
 const test=(key,b)=>{row.tests[++serial+' '+step+' '+key]=Boolean(b);if(!b)throw Error('check')};
 let original;
 const show=async(x,expected)=>{
  await id('show-'+x).waitFor();
  row.probe={field:x,visible:await v(x),button:await v('show-'+x),intact:await val(x)===expected};
  test(x+' hidden',!row.probe.visible&&row.probe.button&&row.probe.intact);delete row.probe;
  test(x+' inaccessible',!(await q('body').ariaSnapshot()).includes(expected)&&!(await q('body').innerText()).includes(expected));
  await c('show-'+x);
  test(x+' explicit',await v(x)&&await val(x)===expected&&await id(x).evaluate(e=>e===document.activeElement));
 };
 const resume=async()=>{
  test('covered',await q('main').evaluate(e=>e.hidden&&e.inert)&&await btn('Resume').isVisible());
  await trigger(btn('Resume'));
  test('QR dismissed',!await q('#qr-modal, canvas, #shareWords').count());
 };
 const cycle=async()=>{await c('hide');await resume()};
 const wiped=async()=>!await q('#shareWords,#verifyShare,#shareA,#shareB,#words,#qr-modal,canvas,#original,#show-original,#show-verifyShare,#show-shareA,#show-shareB').count();
 async function pair(n,first,second,checkBad){
  if(await v('split'))await c('split');
  await c('drill');await id('threshold').selectOption(String(n));await id('profile').selectOption({index:1});
  await f('shareA',first);
  for(const bad of checkBad){
   await f('shareB',bad);await c('combine');await q('.fault').waitFor();
   test('invalid pair stopped',!await v('words')&&await v('shareA')&&await id('combine').isEnabled());
  }
  const independently=spawnSync(process.env.OFFLINE_PYTHON||'python3',['-c',`import json,sys
from shamir_mnemonic import combine_mnemonics
from mnemonic import Mnemonic
samples,known=json.load(sys.stdin)
sys.exit(0 if Mnemonic("english").to_mnemonic(combine_mnemonics(samples))==known else 1)`],{input:JSON.stringify([[first,second],original])});
  test('independent share conversion',independently.status===0);row.referenceMatches++;
  await f('shareB',second);
  await cycle();await cycle();test('no reconstruction until shown',!await v('combine'));
  await show('shareA',first);test('separate second reveal',!await v('shareB')&&!await v('combine'));
  await show('shareB',second);await c('combine');await id('words').waitFor();
  test('exact original',await val('words')===original&&!await q('#shareA,#shareB').count());row.recoveries++;
  await cycle();test('recovery draft covered',!await v('words')&&await v('show-draft'));
  await c('show-draft');test('recovery explicit',await val('words')===original);await c('clear');test('cleared',await wiped());
 }
 async function reviewQR(){
  await c('shareQR');test('warning first',await q('#qr-modal .warning').isVisible()&&!await q('canvas').count());
  await trigger(btn('Reveal one share QR'));await q('#qr-modal canvas').waitFor();
 }
 try{
  await p.goto(url);
  for(const length of [12,24]){
   original='abandon '.repeat(length-1)+(length===12?'about':'art');

  step='legacy-advanced';
  await c('legacy');await q('.legacy .lg-options select').first().selectOption('disguise');await q('.legacy textarea').first().evaluate((e,v)=>{e.focus();e.value=v;e.dispatchEvent(new InputEvent('input',{bubbles:true}));},original);
  await trigger(btn('Reveal result'));await c('twoQR');
  test('advanced warning',await q('main').innerText().then(t=>t.includes(length+'-word')&&/randomness/.test(t)));
  await c('make');test('trust required',await q('.fault').isVisible()&&!await v('showShare'));
  await id('trust').check();await c('make');const qr=[];
  for(const i of [0,1]){
   step='advanced QR '+i;
   await c('showShare');const part=await id('shareWords').textContent();qr.push(part);
   await reviewQR();const canvas=q('#qr-modal canvas');
   const image=Buffer.from(await canvas.evaluate(e=>e.toDataURL().split(',')[1]),'base64');
   const read=spawnSync(process.env.OFFLINE_PYTHON||'python3',['-c',decode],{input:image});
   test('independent QR bytes',read.status===0&&read.stdout.toString()===part);row.qrMatches++;
   const print=btn('Print this share only');test('print gated',await print.isDisabled());
   if(i===0){
    await p.emulateMedia({media:'print'});
    await p.evaluate(()=>{
     window.print=()=>{window.singleShare=document.querySelectorAll('#qr-modal.print-one-share canvas').length===1&&
      !document.querySelector('main').getClientRects().length&&Array.from(document.querySelectorAll('button')).every(e=>!e.getClientRects().length)};
     const box=document.querySelector('.qr-print-controls input');box.click();document.querySelector('.qr-print-controls button').click();
    });
    test('isolated preview and reset',await p.evaluate(()=>window.singleShare&&!document.querySelector('.print-one-share')));
    await p.emulateMedia({media:'screen'});
   }
   await trigger(btn('Close'));test('close remasks',!await v('shareWords'));
   await trigger(btn('Scan one share'));await trigger(btn('Close'));test('cancelled',await val('verifyShare')==='');
   await trigger(btn('Scan one share'));
   await q('#qr-modal input[type=file]').setInputFiles({name:'public.png',mimeType:'image/png',buffer:image});
   await trigger(btn('Replace input with scanned words'));test('import',await val('verifyShare')===part);
   await c('nextShare');
  }
  step='advanced roundtrip';await id('drill').waitFor();await pair(2,qr[0],qr[1],[]);
  }
  test('no errors or denied requests',row.pageErrors===0&&row.requestsDenied===0);row.complete=true;
 }catch(e){
  row.failure={step,type:e.name,line:Number(e.stack.match(/advanced.cjs:(\d+)/)?.[1]),test:serial};
 }finally{
  await context.close();console.log(edition,form,length,serial,row.failure||'complete');
 }
}
(async()=>{
 const b=await pw[engine].launch({headless:true});results.version=b.version();
 try{
  for(const ed of (probe?[probe]:['B2','B3','B4']))for(const n of ['12+24'])
   for(const form of (probe?['expert']:['expert','workbench']))await run(b,ed,form,n);
 }finally{await b.close()}
 results.passed=results.rows.reduce((n,r)=>n+Object.values(r.tests).filter(Boolean).length,0);
 results.failures=results.rows.filter(r=>!r.complete||r.pageErrors||r.requestsDenied).length;
 fs.writeFileSync(dest,JSON.stringify(results,null,2)+'\n');if(results.failures)process.exitCode=1;
})().catch(e=>{console.error(e.name,e.stack.match(/advanced.cjs:[0-9:]+/g));process.exitCode=2});
