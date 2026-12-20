'use strict';
// Local in-memory checks on disposable digital draws, no external services.
// Invoke as node flex-repeat.cjs APP_ROOT chromium|webkit|firefox packaged NEW_JSON
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),pw=require('playwright'),crypto=require('node:crypto');
const [root,engine,phase,output,...pairs]=process.argv.slice(2);
if(!root||!pw[engine]||!['baseline','targeted','packaged'].includes(phase)||!output||fs.existsSync(output))throw Error('Arguments or output');
const old=phase==='baseline',report={engine,phase,host:process.platform,rows:[],exceptions:0,external:0};
function mock() {
 const x=window.lifecycle={calls:[],held:[],clock:[],mode:'reject',planned:0};
 const at=id=>document.getElementById(id);
 const set=window.setTimeout.bind(window),clear=window.clearTimeout.bind(window);
 window.setTimeout=(f,n,...args)=>{
  if(n!==30000)return set(f,n,...args);
  const id=-x.clock.length-1;
  x.clock.push({f,valid:true});
  return id;
 };
 window.clearTimeout=id=>{if(id<0&&x.clock[-id-1])x.clock[-id-1].valid=false;else clear(id)};
 const now=performance.now.bind(performance);
 Object.defineProperty(performance,'now',{value:()=>now()+x.planned,configurable:true});
 Object.defineProperty(navigator,'clipboard',{get(){
  if (x.mode==='absent') return undefined;
  return {writeText(text){
   const match=!!text&&text===at('digital-record').textContent.replace(/\s/g,'');
   x.calls.push(match);
   if(x.mode==='throw') throw Error('simulated denial');
   if(x.mode==='pending') return new Promise((yes,no)=>x.held.push({yes,no}));
   if(x.mode==='success') return Promise.resolve();
   return Promise.reject(new Error('simulated denial'));
  }};
 }});
 x.action=async (...steps)=>{
  for (const step of steps) {
   if (step.startsWith('@')) {x.mode=step.slice(1);continue}
   if (step.startsWith('+')) {x.planned+=Number(step.slice(1));continue}
   if(step==='fireOld')x.oldTimer.f();
   else if(step==='saveTimer')x.oldTimer=x.clock.findLast(c=>c.valid);
   else if(step==='deadline'){const earliest=x.clock.find(c=>c.valid);earliest.valid=false;earliest.f();}
   else if(step==='remember'){
    x.expected=at('digital-record').textContent.replace(/\s/g,'');
    x.record=at('digital-record');x.face=at('digital-face');
   }
   else if(step==='storeField'){x.field=document.querySelector('.roll-manual');}
   else if(step==='once')[...document.querySelectorAll('button')].find(b=>b.textContent==='Roll once').click();
   else if(step==='leave')[...document.querySelectorAll('main button')].find(b=>/home/i.test(b.textContent)).click();
   else if(step==='restart')[...document.querySelectorAll('main button')].find(b=>/Discard .*restart/i.test(b.textContent)).click();
   else if(step==='deny')x.held.shift().no();
   else if(step==='lastDenied')x.held.pop().no();
   else if(step==='resolve')x.held.shift().yes();
   else if(step==='blur')window.dispatchEvent(new Event('blur'));
   else if(step==='print')window.dispatchEvent(new Event('beforeprint'));
   else if(step==='resume')[...document.querySelectorAll('button')].find(b=>b.textContent==='Resume').click();
   else {
    if(!at(step)||at(step).disabled||at(step).hidden)throw Error('control unavailable');
    at(step).click();
   }
   await Promise.resolve();
  }
 };
 x.read=()=>{
  const v=document.querySelector('.roll-manual'),b=at('digital-record'),f=at('digital-face'),panel=at('dice-review-panel');
  const text=b?.textContent.replace(/\s/g,'');
  return {
   on:!!b&&!b.hidden&&!f.hidden&&b.getClientRects().length>0&&!!text&&text.slice(-1)===f.textContent,
   covered:!b||b.hidden&&f.hidden&&!b.textContent&&!f.textContent,
   manual:!!v&&!!v.value&&v.value===x.expected&&v.getClientRects().length>0,
   selected:!!v&&v.selectionStart===0&&v.selectionEnd===v.value.length,
   detached:!x.field||!x.field.isConnected&&!x.field.value&&x.field.selectionStart===x.field.selectionEnd,
   retired:!v&&!at('confirm-roll-copy')&&!at('cancel-roll-copy')&&(!panel||panel.hidden&&!panel.childElementCount),
   optional:!b||at('copy-digital').getAttribute('aria-expanded')==='false',
   match:!!x.expected&&text===x.expected,
   count:text?.length||0,prefix:!!x.expected&&!!text&&text.startsWith(x.expected),
   copied:!!document.querySelector('main')&&/digits copied/.test(document.querySelector('main').innerText),
   valid:x.calls.every(Boolean),calls:x.calls.length
  };
 };
}
const save=()=>fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
async function run(browser,pair){
 const [ed,form]=pair.split('/'),flex=ed==='B4'&&form==='expert';
 const doc=path.resolve(root,ed,'release',form+'.html'),url=pathToFileURL(doc).href;
 const row={ed,form,sha256:crypto.createHash('sha256').update(fs.readFileSync(doc)).digest('hex'),tests:{},ax:0,configs:0};
 report.rows.push(row);
 const c=await browser.newContext({serviceWorkers:'block',permissions:[],acceptDownloads:false,offline:engine!=='webkit',reducedMotion:'reduce'});
 await c.route('**/*',r=>r.request().url().split('#')[0]===url?r.continue():(report.external++,r.abort()));
 await c.routeWebSocket('**/*',s=>{report.external++;s.close()});
 await c.addInitScript(mock);
 const p=await c.newPage();p.setDefaultTimeout(30000);p.on('pageerror',()=>report.exceptions++);
 const command=(...args)=>p.evaluate(steps=>window.lifecycle.action(...steps),args);
 const read=()=>p.evaluate(()=>window.lifecycle.read());
 const check=(key,x)=>{if(Object.hasOwn(row.tests,key))throw Error('duplicate');row.tests[key]=!!x};
 async function covered(key,on=false,removed=false){
  const s=await read(),ax=await p.locator('body').ariaSnapshot();
  row.ax++;
  const leaked=await p.evaluate(snapshot=>{
   const x=window.lifecycle,b=x.expected;
   return /digits for manual copy/.test(snapshot)||!!(b?.length>=12&&snapshot.replace(/\s/g,'').includes(b));
  },ax);
  check(key,s.valid&&s.retired&&s.optional&&s.detached&&!s.copied&&(on?s.on&&s.match:s.covered)&&
   (on?!/digits for manual copy/i.test(ax):!leaked)&&(!removed||await p.locator('#digital-record').count()===0));
 }
 const show='review-digital',copy='copy-digital',confirm='confirm-roll-copy',cancel='cancel-roll-copy';
 const open=[copy,confirm];
 async function start(bits=128,n=55,rule='seed',single=false){
   await p.evaluate(()=>document.getElementById('create').click());
   if(await p.isVisible('#agree'))await p.evaluate(()=>{document.getElementById('agree').click();document.getElementById('enter').click()});
   await p.evaluate(([bits,rule,flex])=>{
     const el=id=>document.getElementById(id);
     const sel=(id,s)=>{el(id).value=s;for(const k of ['input','change'])el(id).dispatchEvent(new Event(k,{bubbles:true}))};
     sel('length',String(bits));sel('method','digital');
     if(flex)el('rule-'+rule).click();
     for(const id of ['empty','review'])if(!el(id).checked)el(id).click();
     el('begin').click();
   },[bits,rule,flex]);
   await p.locator('#batch').waitFor();
   if(flex)await p.fill('#add-count',String(n));
   await command(single?'once':'batch','remember');
 }
 try{
  await p.goto(url);
  await p.waitForSelector('#create');
  row.stage='Z';
  for(const [bits,n] of [[128,55],[160,67],[192,80],[224,92],[256,105]]){
   for(const rule of flex?([128,256].includes(bits)?['seed','literal','ian']:['seed','ian']):['seed']){
    const label='Z '+bits+' '+rule;
    await start(bits,n,rule);
    check(label+' first',(await read()).count===n);
    if(flex){
     check(label+' chosen',await p.isChecked('#rule-'+rule));

    }
    await command('@reject',...open,'storeField');
    const v=await read();check(label+' fallback',v.manual&&v.selected);
    await command('deadline');await covered(label+' expiry');
    await command(show);check(label+' retained',(await read()).match);
    await command('@pending',...open,show,'deny');
    await covered(label+' delayed denial');
    await command(show);
    if(flex){
     check(label+' still chosen',await p.isChecked('#rule-'+rule));
     await command('@pending',...open,rule==='ian'?'rule-seed':'rule-ian','deny');
     // Once Mask has been used, refresh conceals the primary too.
     await covered(label+' method');
     await command(show);check(label+' same after method',(await read()).match);
    }
    await command('clear');await covered(label+' clear',false,true);
    row.configs++;
   }
  }
  row.complete=true;delete row.stage;
 }catch(e){row.error=e.name;row.line=Number(e.stack?.match(/flex-repeat.cjs:(\d+)/)?.[1])||0}
 finally{await c.close();save();console.log(phase,pair,row.stage||'done',row.line||'',Object.keys(row.tests).filter(k=>!row.tests[k]))}
}
(async()=>{
 const b=await pw[engine].launch({headless:true});report.version=b.version();
 try{for(const pair of pairs.length?pairs:['B4/expert'])await run(b,pair)}
 finally{await b.close();save()}
 if(report.exceptions||report.external||report.rows.some(r=>!r.complete||Object.values(r.tests).some(x=>!x)))process.exitCode=1;
})().catch(e=>{console.log(e.name);process.exitCode=1});
