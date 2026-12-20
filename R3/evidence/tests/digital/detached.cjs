'use strict';
// EX-DETACHED-TEXT. Observe deliberate rejection without retaining heap contents.
// Use a controlled disposable fixture which the default method MUST reject.
// Clipboard mock always denies. No OS clipboard, wallet or network access.
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),fs=require('node:fs');
const [root,file,...pages]=process.argv.slice(2);
if(!root || !file || fs.existsSync(file)) throw Error('arguments');
const report={rows:[],external:0,exceptions:0};
const items=pages.length?pages:['B2','B3','B4'].flatMap(e=>[e+'/expert',e+'/workbench']);
(async()=>{
 const b=await chromium.launch({headless:true}); report.engine=b.version();
 try {
 for(const pair of items){
  const [ed,form]=pair.split('/');
  const url=pathToFileURL(root+'/'+ed+'/release/'+form+'.html').href;
  const c=await b.newContext({offline:true,permissions:[],acceptDownloads:false,serviceWorkers:'block'});
  await c.route('**/*',q=>q.request().url()===url?q.continue():(report.external++,q.abort()));await c.routeWebSocket('**/*',s=>{report.external++;s.close()});
  const p=await c.newPage();p.setDefaultTimeout(40000);
  p.on('pageerror',()=>report.exceptions++);
  const cdp=await c.newCDPSession(p);
  const collect=async()=>{
    for(let i=0;i<2;i++)await cdp.send('HeapProfiler.collectGarbage');
    return await p.evaluate(()=>window.retired.map(ref=>!!ref.deref()));
  };
  const axClean=async()=>{
    const ax=await cdp.send('Accessibility.getFullAXTree');
    return !ax.nodes.some(n=>[n.name,n.value,n.description].some(f=>/manual copy|digital rolls|6{5}/i.test(String(f?.value||''))));
  };
  for (const scenario of ['pending','manual']){
   const r={ed,form,scenario};report.rows.push(r);
   await p.goto(url);await p.waitForSelector('#create');
   Object.assign(r,await p.evaluate(async scenario=>{
    const el=id=>document.getElementById(id),click=id=>el(id).click();
    click('create');if(el('agree')){click('agree');click('enter')}
    for (const [id,value] of [['length','128'],['method','digital']]) {
      el(id).value=value;el(id).dispatchEvent(new Event('change',{bubbles:true}));
    }
    click('empty');click('review');click('begin');if(el('add-count'))el('add-count').value='55';
    // A deliberately out-of-range fixture. Never create a key or output.
    let counter=0;
    Object.defineProperty(crypto,'getRandomValues',{value:b=>{
      for(let i=0;i<b.length;i++)b[i]=5+6*((counter+i)%42);counter++;
      return b;
    }});
    Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((yes,no)=>{window.deny=no})}});
    click('batch');
    const old=el('digital-record'),face=el('digital-face');
    if(old.textContent.replace(/\s/g,'')!=='6'.repeat(55))throw Error('Fixture');
    click('copy-digital');click('confirm-roll-copy');
    if(typeof window.deny!=='function')throw Error('Mock');
    if(scenario==='manual'){window.deny();delete window.deny;await Promise.resolve()}
    const field=document.querySelector('.roll-manual');
    if(scenario==='manual'&&!(field?.value.length===55&&field.selectionEnd-field.selectionStart===55))throw Error('Preparation');
    window.retired=[old,face,...(field?[field]:[])].map(item=>new WeakRef(item));
    click('generate');
    const rejected=/Batch rejected/.test(document.body.innerText);
    if(!rejected)throw Error('Rejected batch');
    return {
      rejected,present:!!document.querySelector('#digital-record,#digital-face,.roll-manual'),
      detached:!old.isConnected&&!face.isConnected,
      oldText:!!old.textContent,faceText:!!face.textContent,
      oldVisible:!!(old.getClientRects().length||face.getClientRects().length),
      oldManualWiped:field?!field.isConnected&&!field.value&&!field.selectionStart&&!field.selectionEnd:null,
      documentSelected:!!getSelection().toString(),
    };
   },scenario));
   r.axClean=await axClean();
   r.weakLiveBeforeSettlement=await collect();
   if (scenario==='pending')await p.evaluate(async()=>{window.deny();delete window.deny;await Promise.resolve()});
   r.absentAfterSettlement=await p.evaluate(()=>!document.querySelector('#digital-record,#digital-face,.roll-manual')&&!getSelection().toString());
   r.weakLiveAfterSettlement=await collect();
   r.axCleanAfter=await axClean();
   r.freshClean=await p.evaluate(()=>{
     const click=id=>document.getElementById(id).click();
     [...document.querySelectorAll('main button')].find(b=>b.textContent==='Start again').click();
     if(document.getElementById('agree')){click('agree');click('enter')}
     const el=document.getElementById('method');el.value='digital';el.dispatchEvent(new Event('change',{bubbles:true}));
     for(const id of ['empty','review'])if(!document.getElementById(id).checked)click(id);
     click('begin');
     const batch=document.getElementById('digital-record'),face=document.getElementById('digital-face');
     return !!(batch&&face)&&!batch.textContent&&!/\d/.test(face.textContent)
       &&!document.querySelector('.roll-manual')&&!getSelection().toString();
   });
   r.weakLiveAfterRestart=await collect();
   await p.evaluate(()=>document.getElementById('clear').click());
   r.weakLiveAfterClear=await collect();
   fs.writeFileSync(file,JSON.stringify(report,null,2)+'\n');
  }
  await c.close();
  console.log('done',pair);
 }
 } finally {await b.close();fs.writeFileSync(file,JSON.stringify(report,null,2)+'\n')}
})().catch(e=>{console.log(e.name,e.stack?.match(/detached\.cjs:(\d+)/)?.[1]);process.exitCode=1});
