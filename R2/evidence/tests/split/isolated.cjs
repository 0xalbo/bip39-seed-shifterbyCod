'use strict';
// Serial, focused-page control. Programmatic actions still use the packaged UI,
// its validation, async share implementation, visibility and disclosure handlers.
const pw=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const [root,engine,dest]=process.argv.slice(2);
if(!root||!['firefox','chromium'].includes(engine)||!dest||fs.existsSync(dest))throw Error('Use a new result location');
const results={engine,offline:true,rows:[]};
const ref=`import json,sys
from mnemonic import Mnemonic
from shamir_mnemonic import combine_mnemonics
from PIL import Image
import io,base64,zxingcpp
s=json.load(sys.stdin)
matches=0
for a,b in s['pairs']:
 if Mnemonic('english').to_mnemonic(combine_mnemonics([a,b]))==s['known']: matches+=1
codes=0
for pic,record in s['images']:
 sym=zxingcpp.read_barcode(Image.open(io.BytesIO(base64.b64decode(pic))))
 if sym and sym.bytes==record.encode():codes+=1
print(json.dumps([matches,codes]))`;
async function run(browser,ed,form){
 const url=pathToFileURL(path.resolve(root,ed,'release',form+'.html')).href;
 const c=await browser.newContext({offline:true,acceptDownloads:false,permissions:[],serviceWorkers:'block'});
 let errors=0,external=0;await c.route('**/*',r=>r.request().url().split('#')[0]===url?r.continue():(external++,r.abort()));
 await c.routeWebSocket('**/*',w=>{external++;return w.close()});
 const p=await c.newPage();p.on('pageerror',()=>errors++);p.setDefaultTimeout(30000);await p.clock.install();
 for(const length of [12,24]){
  const r={edition:ed,form,length,tests:{},pageSha256:require('crypto').createHash('sha256').update(fs.readFileSync(new URL(url))).digest('hex')};results.rows.push(r);
  let step='launch';
  try{
   await p.goto(url);await p.locator('#split').waitFor();
   await p.evaluate(n=>{
    const tests={},known='abandon '.repeat(n-1)+(n===12?'about':'art'),pairs=[],images=[];
    const $=s=>document.querySelector(s),id=x=>document.getElementById(x);
    const shown=e=>!!e&&!e.closest('[hidden],[inert]')&&!!e.getClientRects().length;
    const label=(name,root=document)=>[...root.querySelectorAll('button')].find(e=>e.textContent===name&&shown(e));
    const test=(s,b)=>{tests[(Object.keys(tests).length+1)+' '+s]=!!b;if(!b)throw Error('observed false')};
    const click=x=>{const e=typeof x==='string'?id(x):x;if(!shown(e)||e.disabled)throw Error('control');e.focus();e.click()};
    const fill=(x,v)=>{const e=id(x);if(!shown(e))throw Error('input');e.focus();e.value=v;e.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertText'}));e.dispatchEvent(new Event('change',{bubbles:true}));test('input delivered',e.value===v)};
    const resume=()=>{test('overlay',$('main').hidden&&$('main').inert);click(label('Resume'));test('no QR or share after Resume',!$('#qr-modal,#shareWords,canvas'))};
    const mask=()=>{click('hide');resume()};
    const reveal=(x,v)=>{test(x+' retained',id(x).value===v);test(x+' hidden',!shown(id(x)));test(x+' explicit control',shown(id('show-'+x)));click('show-'+x);test(x+' explicit recovery',shown(id(x))&&id(x).value===v&&document.activeElement===id(x))};
    const wait=async selector=>{for(let j=0;j<500;j++){if(shown($(selector)))return;await new Promise(r=>setTimeout(r,30))}throw Error('timeout')};
    const clear=()=>test('no retained controls',!$('#shareWords,#shareA,#shareB,#words,#original,#verifyShare,#qr-modal,canvas'));
    window.control={tests,known,pairs,images,$,id,shown,label,test,click,fill,resume,mask,reveal,wait,clear};
    click('split');fill('original',known);mask();mask();reveal('original',known);
    window.dispatchEvent(new Event('blur'));reveal('original',known);
    Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));delete document.hidden;document.dispatchEvent(new Event('visibilitychange'));reveal('original',known);
   },length);
   step='simulated idle';await p.clock.fastForward(601000);
   await p.evaluate(()=>{
    const {tests,known,pairs,images,$,id,shown,label,test,click,fill,resume,mask,reveal,wait,clear}=window.control;
    resume();reveal('original',known);click(label('Read QR code'));click(label('Close'));reveal('original',known);
    const field=id('original');field.focus();field.value='aba';field.setSelectionRange(3,3);field.dispatchEvent(new InputEvent('input',{inputType:'insertText',bubbles:true}));test('offers',$('.word-choice'));mask();test('suggestions gone',!$('.word-choice')&&!shown(id('word-check')));reveal('original','aba');click('clear');clear();
   });
   step='all pairs';
   const sample=await p.evaluate(async()=>{
    const {tests,known,pairs,images,$,id,shown,label,test,click,fill,resume,mask,reveal,wait,clear}=window.control;
    const sets=[];
    for(const n of [2,3]){
     click('split');fill('original',known);fill('threshold',String(n));click('make');test('consent required',$('.fault')&&!id('showShare'));
     click('trust');click('make');await wait('#showShare');const parts=[];
     for(let i=0;i<n;i++){
      click('showShare');const part=id('shareWords').textContent;parts.push(part);
      test('length and uniqueness',part.split(' ').length===(known.split(' ').length===12?20:33)&&parts.indexOf(part)===i);
      fill('verifyShare','intentional error');test('focus hides share',!id('shareWords'));click('nextShare');test('incorrect transcription blocked',$('.fault')&&id('verifyShare'));
      fill('verifyShare',part);click('showShare');mask();mask();test('reveal reset',label('Reveal share words')&&!shown(id('nextShare')));reveal('verifyShare',part);
      click('showShare');test('same explicit share',id('shareWords').textContent===part);
      if(n===2){
       click('shareQR');test('warning',$('#qr-modal .warning')&&!$('canvas'));click(label('Reveal one share QR'));images.push([$('canvas').toDataURL().split(',')[1],part]);
       if(!i){click(label('Hide now',id('qr-modal')));resume()}else click(label('Close'));
       test('QR exit remasks',label('Reveal share words')&&!$('#qr-modal,canvas,#shareWords'));reveal('verifyShare',part);
      }
      click('nextShare');
     }
     sets.push(parts);clear();
     for(const [a,b] of n===2?[[1,0]]:[[0,1],[2,0],[1,2]]){
      if(shown(id('split')))click('split');click('drill');fill('profile',id('profile').options[1].value);fill('threshold',String(n));fill('shareA',parts[a]);
      if(n===2||a===0){
       for(const invalid of ['',parts[a],...(n===3?[sets[0][1]]:[])]){
        fill('shareB',invalid);click('combine');await wait('.fault');test('bad pair blocked',!id('words')&&shown(id('shareA')));
       }
      }
      fill('shareB',parts[b]);mask();mask();test('action covered',!shown(id('combine')));
      reveal('shareA',parts[a]);test('second stays masked',!shown(id('shareB'))&&!shown(id('combine')));reveal('shareB',parts[b]);click('combine');await wait('#words');
      test('precise reconstruction',id('words').value===known&&!id('shareA')&&!id('shareB'));pairs.push([parts[a],parts[b]]);
      mask();test('restored phrase hidden',!shown(id('words'))&&shown(id('show-draft')));click('show-draft');test('restored on request',id('words').value===known);click('clear');clear();
     }
    }
    click('split');click('drill');fill('shareA',pairs[0][0]);fill('shareB',pairs[0][1]);click('hide');click(label('Clear session',$('dialog[open]')));clear();
    click('split');click('drill');return {known,pairs,images};
   });
   step='independent references';
   const output=require('child_process').spawnSync(process.env.OFFLINE_PYTHON||'python3',['-c',ref],{input:JSON.stringify(sample)});
   const [pairs,codes]=JSON.parse(output.stdout);r.referenceMatches=pairs;r.qrMatches=codes;
   if(pairs!==4||codes!==2)throw Error('reference');
   step='undo';for(const i of ['#shareA','#shareB'])await p.locator(i).press('Control+z');
   r.tests=await p.evaluate(()=>{
    const {tests,known,pairs,$,id,shown,test,click,fill,clear}=window.control;
    test('Undo after Clear',!id('shareA').value&&!id('shareB').value);fill('shareA',pairs[0][0]);fill('shareB',pairs[0][1]);click('session');clear();click('agree');click('enter');click('split');test('private empty',!id('original').value);fill('original',known);click('session');clear();click('split');click('drill');fill('shareA',pairs[0][0]);fill('shareB',pairs[0][1]);click($('main .back'));clear();
    delete window.control;return tests;
   });
   step='navigation';const clean=()=>p.evaluate(()=>!document.querySelector('#shareWords,#qr-modal,canvas')&&['shareA','shareB','verifyShare'].every(x=>!document.getElementById(x)?.value));
   await p.goBack();r.tests.back=await clean();await p.goForward();r.tests.forward=await clean();
   await p.goto(url);await p.evaluate(()=>{for(const id of ['split','drill'])document.getElementById(id).click();document.getElementById('shareA').value='temporary trial'});await p.reload();r.tests.reload=await clean();
   r.complete=Object.values(r.tests).every(Boolean);
  }catch(e){r.failure={step,type:e.name,line:Number(e.stack.match(/isolated.cjs:(\d+)/)?.[1])};r.tests=await p.evaluate(()=>window.control?.tests||{}).catch(()=>({}))}
  r.pageErrors=errors;r.requestsDenied=external;console.log(ed,form,length,Object.keys(r.tests).length,r.failure||r.complete);
 }
 await c.close();
}
(async()=>{const b=await pw[engine].launch({headless:true});results.version=b.version();try{
 for(const ed of ['B2','B3','B4'])for(const form of ['expert','workbench'])await run(b,ed,form);
}finally{await b.close()}
results.passed=results.rows.reduce((n,r)=>n+Object.values(r.tests).filter(Boolean).length,0);
results.failures=results.rows.filter(r=>!r.complete||r.pageErrors||r.requestsDenied).length;
fs.writeFileSync(dest,JSON.stringify(results,null,2)+'\n');if(results.failures)process.exitCode=1;
})().catch(e=>{console.error(e.name,e.stack.match(/isolated.cjs:[0-9:]+/g));process.exitCode=2});
