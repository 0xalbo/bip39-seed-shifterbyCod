'use strict';
// ADD-SPLIT-MASK / SPLIT-01 / SPLIT-02. Public zero entropy examples only.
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
 const p=await context.newPage();p.on('pageerror',()=>row.pageErrors++);p.setDefaultTimeout(18000);
 const q=s=>p.locator(s), btn=name=>p.getByRole('button',{name,exact:true});
 const id=x=>q('#'+x), c=x=>id(x).click(), v=x=>id(x).isVisible(),f=(x,val)=>id(x).fill(val), val=x=>id(x).inputValue();
 let step='start', serial=0;
 const test=(key,b)=>{row.tests[++serial+' '+step+' '+key]=Boolean(b);if(!b)throw Error('check')};
 const original='abandon '.repeat(length-1)+(length===12?'about':'art');
 const show=async(x,expected)=>{
  test(x+' hidden',!await v(x)&&await v('show-'+x)&&await val(x)===expected);
  test(x+' inaccessible',!(await q('body').ariaSnapshot()).includes(expected)&&!(await q('body').innerText()).includes(expected));
  await c('show-'+x);
  test(x+' explicit',await v(x)&&await val(x)===expected&&await id(x).evaluate(e=>e===document.activeElement));
 };
 const resume=async()=>{
  test('covered',await q('main').evaluate(e=>e.hidden&&e.inert)&&await btn('Resume').isVisible());
  await btn('Resume').click();
  test('QR dismissed',!await q('#qr-modal, canvas, #shareWords').count());
 };
 const cycle=async()=>{await c('hide');await resume()};
 const wiped=async()=>!await q('#shareWords,#verifyShare,#shareA,#shareB,#words,#qr-modal,canvas,#original,#show-original,#show-verifyShare,#show-shareA,#show-shareB').count();
 async function begin(n){
  await c('split');await f('original',original);await id('threshold').selectOption(String(n));
  await c('make');test('consent required',await q('.fault').isVisible()&&!await v('showShare'));
  await id('trust').check();await c('make');await id('showShare').waitFor();
 }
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
  await btn('Reveal one share QR').click();await q('#qr-modal canvas').waitFor();
 }
 try{
  await p.clock.install();await p.goto(url);await c('split');await f('original',original);
  step='original';
  await cycle();await cycle();test('action and checks hidden',!await v('make')&&!await v('word-check'));await show('original',original);
  await p.evaluate(()=>window.dispatchEvent(new Event('blur')));await show('original',original);
  await p.evaluate(()=>{
   Object.defineProperty(document,"hidden",{value:true,configurable:true});
   document.dispatchEvent(new Event("visibilitychange"));
   delete document.hidden;
   document.dispatchEvent(new Event("visibilitychange"));
  });
  test('simulated tab remasks',!await v('original'));await show('original',original);
  await p.clock.fastForward(601000);await resume();await show('original',original);
  await btn('Read QR code').click();await btn('Close').click();await show('original',original);
  await f('original','');await id('original').pressSequentially('aba');
  test('pending offers',await q('.word-choice').count()>0);await cycle();
  test('no residual suggestions',!await q('.word-choice').count()&&!await v('word-check'));await show('original','aba');
  await c('clear');test('active clear',await wiped());
  const sets=[];
  for(const n of [2,3]){
   step='set'+n;await begin(n);const parts=[];
   for(let i=0;i<n;i++){
    step='member'+n+'-'+i;
    await c('showShare');const part=await id('shareWords').textContent();parts.push(part);
    test('length and unique',part.split(' ').length===(length===12?20:33)&&parts.indexOf(part)===i);
    await f('verifyShare','mistyped');test('focus conceals share',!await v('shareWords'));
    await c('nextShare');test('wrong transcription rejected',await q('.fault').isVisible()&&await v('verifyShare'));
    await f('verifyShare',part);await c('showShare');await cycle();await cycle();
    test('share closed and button reset',!await v('shareWords')&&await btn('Reveal share words').isVisible()&&!await v('nextShare'));
    await show('verifyShare',part);
    await c('showShare');test('same share after explicit reveal',await id('shareWords').textContent()===part);
    if(n===2){
     await reviewQR();
     if(i===0){await q('#qr-modal').getByText('Hide now',{exact:true}).click();await resume()}
     else {await p.keyboard.press('Escape');await id('qr-modal').waitFor({state:'detached'})}
     test('QR dismissal remasks',!await v('shareWords')&&await btn('Reveal share words').isVisible());
     await show('verifyShare',part);
    }
    await c('nextShare');
   }
   sets.push(parts);await id('drill').waitFor();test('completed with no drafts',await wiped());
   for(const [a,b] of n===2?[[1,0]]:[[0,1],[2,0],[1,2]]){
    step='pair'+n+'-'+a+b;
    await pair(n,parts[a],parts[b],a===0||n===2?['',parts[a],...(n===3?[sets[0][1]]:[])]:[]);
   }
  }
  step='legacy-advanced';
  await c('legacy');await q('.legacy .lg-options select').first().selectOption('disguise');await q('.legacy textarea').first().fill(original);
  await btn('Reveal result').click();await c('twoQR');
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
   await btn('Close').click();test('close remasks',!await v('shareWords'));
   await btn('Scan one share').click();await btn('Close').click();test('cancelled',await val('verifyShare')==='');
   await btn('Scan one share').click();
   await q('#qr-modal input[type=file]').setInputFiles({name:'public.png',mimeType:'image/png',buffer:image});
   await btn('Replace input with scanned words').click();test('import',await val('verifyShare')===part);
   await c('nextShare');
  }
  step='advanced roundtrip';await id('drill').waitFor();await pair(2,qr[0],qr[1],[]);
  step='navigation';await c('split');await c('drill');await f('shareA',qr[0]);await f('shareB',qr[1]);
  await c('hide');await q('dialog[open]').getByText('Clear session',{exact:true}).click();test('hidden clear',await wiped());
  await c('split');await c('drill');await id('shareA').press('Control+z');await id('shareB').press('Control+z');
  test('undo does not restore',!await val('shareA')&&!await val('shareB'));
  await f('shareA',qr[0]);await f('shareB',qr[1]);await c('session');test('mode clears',await wiped());
  await c('agree');await c('enter');await c('split');test('empty practice',!await val('original'));
  await f('original',original);await c('session');test('return clears',await wiped());
  await c('split');await c('drill');await f('shareA',qr[0]);await f('shareB',qr[1]);
  await q('main .back').click();test('leave clears',await wiped());
  const clean=async()=>p.evaluate(()=>!document.querySelector('#shareWords,#qr-modal,canvas')&&
   ['shareA','shareB','verifyShare'].every(x=>!document.getElementById(x)?.value));
  await p.goBack();test('back',await clean());await p.goForward();test('forward',await clean());
  await p.reload();if(!await v('split'))await c('clear');await c('split');await c('drill');await f('shareA',qr[1]);await p.reload();test('reload',await clean());
  test('no errors or denied requests',row.pageErrors===0&&row.requestsDenied===0);row.complete=true;
 }catch(e){
  row.failure={step,type:e.name,line:Number(e.stack.match(/suite.cjs:(\d+)/)?.[1]),test:serial};
 }finally{
  await context.close();console.log(edition,form,length,serial,row.failure||'complete');
 }
}
(async()=>{
 const b=await pw[engine].launch({headless:true});results.version=b.version();
 try{
  for(const ed of (probe?[probe]:['B2','B3','B4']))for(const n of (probe?[12]:[12,24]))
   await Promise.all((probe?['expert']:['expert','workbench']).map(form=>run(b,ed,form,n)));
 }finally{await b.close()}
 results.passed=results.rows.reduce((n,r)=>n+Object.values(r.tests).filter(Boolean).length,0);
 results.failures=results.rows.filter(r=>!r.complete||r.pageErrors||r.requestsDenied).length;
 fs.writeFileSync(dest,JSON.stringify(results,null,2)+'\n');if(results.failures)process.exitCode=1;
})().catch(e=>{console.error(e.name,e.stack.match(/suite.cjs:[0-9:]+/g));process.exitCode=2});
