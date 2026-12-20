// EX-ENTRY-MANUAL. Local, disposable fixtures only. No OS clipboard.
'use strict';
const pw=require('playwright'),path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto'),url=require('node:url');
const [root,output,engine='chromium',scope='all']=process.argv.slice(2);
if(!root||!output||fs.existsSync(output)||!['chromium','webkit','firefox'].includes(engine))throw Error('Supply root and fresh output path');
const trial=['reject-immediate','reject-delayed','reject-expired','cancel-pending','mask-manual','edit-pending'];
const check=ok=>{if(!ok)throw Error('assertion')};
(async()=>{
 const b=await pw[engine].launch({headless:true});
 const report={engine,version:b.version(),blocked:0,errors:0,rows:[]};
 const save=()=>fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
 try{
 for(const edition of ['B2','B3','B4'])for(const form of ['expert','workbench']){
  if(scope==='pilot'&&(edition!=='B2'||form!=='expert'))continue;
  const file=path.resolve(root,edition,'release',form+'.html'),uri=url.pathToFileURL(file).href;
  const digest=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  const c=await b.newContext({offline:engine!=='webkit',permissions:[],serviceWorkers:'block',acceptDownloads:false});
  await c.route('**/*',r=>r.request().url()===uri?r.continue():(report.blocked++,r.abort()));
  await c.routeWebSocket('**/*',s=>{report.blocked++;s.close()});
  await c.addInitScript(()=>{
   const record='1234564326513'.repeat(5).slice(0,55);
   const id=k=>document.getElementById(k), sample=()=>document.querySelector('.roll-manual');
   let rejectCopy=null, fieldNode=null, previewNode=null, writes=0, transmitted=false;
   Object.defineProperty(navigator,'clipboard',{value:{writeText:v=>new Promise((_,reject)=>{
    transmitted=v===record;writes++;rejectCopy=()=>reject(Error('mock'));
   })}});
   for(const k of ['usb','hid','serial','bluetooth','mediaDevices'])Object.defineProperty(navigator,k,{value:undefined});
   // Preserve old node references solely to check that detached content is blank.
   window.probe={
    begin(field){
     rejectCopy=null;fieldNode=null;previewNode=null;writes=0;transmitted=false;
     if(!id(field)||!id('review-'+field))return false;
     for(const k of ['first','second']){
      id(k).focus();id(k).value=field===k?record:'';id(k).dispatchEvent(new Event('input',{bubbles:true}));
     }
     id('review-'+field).click();
     previewNode=document.querySelector('#dice-review-panel .roll-value');
     return !!previewNode?.getClientRects().length&&previewNode.textContent.replace(/\s/g,'')===record&&id('review-'+field).getAttribute('aria-expanded')==='true';
    },
    confirm(){
     id('copy-rolls').click();id('confirm-roll-copy').click();
     return !!rejectCopy&&transmitted&&writes===1;
    },
    reject(){rejectCopy()},
    inspect(){
     fieldNode=sample();
     return !!fieldNode?.getClientRects().length&&fieldNode.value===record&&fieldNode.readOnly&&fieldNode.selectionStart===0&&fieldNode.selectionEnd===record.length;
    },
    act({field,scenario}){
     if(scenario==='cancel-pending')id('cancel-roll-copy').click();
     if(scenario==='mask-manual')id('review-'+field).click();
     if(scenario==='edit-pending'){
      id(field).value='123';id(field).dispatchEvent(new Event('input',{bubbles:true}));
     }
    },
    closed({field,scenario}){
     return {panel:id('dice-review-panel').hidden,
      noFallback:!sample()&&!id('confirm-roll-copy'),
      noPlaintext:['first','second'].every(k=>id(k).type==='password'),
      collapsed:['first','second'].every(k=>id('review-'+k).getAttribute('aria-expanded')==='false'),
      wiped:!previewNode.textContent&&(!fieldNode||(!fieldNode.value&&fieldNode.selectionStart===0&&fieldNode.selectionEnd===0)),
      retained:id(field).value===(scenario==='edit-pending'?'123':record)&&id(field==='first'?'second':'first').value==='',
      singleWrite:writes===1};
    }
   };
  });
  const p=await c.newPage();p.setDefaultTimeout(20000);p.on('pageerror',()=>report.errors++);
  await p.clock.install({time:new Date('2026-12-01T00:00:00Z')});
  await p.clock.pauseAt(new Date('2026-12-01T00:01:00Z'));
  const a=id=>p.locator('#'+id),click=id=>a(id).click();
  const ex=(op,arg)=>p.evaluate(([op,arg])=>window.probe[op](arg),[op,arg]);
  for(const method of ['physical','hybrid']){
   await p.goto(uri);await click('create');if(await a('agree').isVisible()){await a('agree').check();await click('enter');}
   await a('length').selectOption('128');await a('method').selectOption(method);
   await a('empty').check();await a('review').check();await click('begin');await a('first').waitFor();
   for(const field of ['first','second'])for(const scenario of trial){
    const item={edition,form,digest,method,field,scenario};report.rows.push(item);
    const args={field,scenario};
    try{
     check(item.review=await ex('begin',field));
     const delay=scenario==='reject-delayed';
     if(!delay)await p.clock.fastForward(10000);
     check(item.confirmed=await ex('confirm'));
     if(delay)await p.clock.fastForward(10000);
     if(['reject-immediate','reject-delayed','mask-manual'].includes(scenario)){
      await ex('reject');check(item.selected=await ex('inspect'));
     }
     if(['mask-manual','cancel-pending','edit-pending'].includes(scenario)){
      await ex('act',args);
      if(scenario!=='mask-manual')await ex('reject');
      item.early=await ex('closed',args);check(Object.values(item.early).every(Boolean));
     }
     await p.clock.fastForward(21000);
     if(scenario==='reject-expired')await ex('reject');
     item.at31=await ex('closed',args);check(Object.values(item.at31).every(Boolean));
     item.complete=true;
    }catch(e){item.failure=e.name; item.line=Number(e.stack.match(/secondary-copy\.cjs:(\d+)/)?.[1]||0)}
   }
   await click('clear');save();
  }
  await c.close();
 }
 }finally{await b.close();save()}
 const done=report.rows.filter(r=>r.complete).length;
 console.log(engine,report.rows.length,done);
 check(done===(scope==='pilot'?24:144)&&!report.blocked&&!report.errors);
})().catch(e=>{console.log(e.name,Number(e.stack.match(/secondary-copy\.cjs:(\d+)/)?.[1]||0));process.exitCode=1});
