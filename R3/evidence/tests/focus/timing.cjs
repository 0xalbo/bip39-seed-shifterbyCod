'use strict';
// Focus lifecycle checks on fresh unpacked R2 or R3 pages. No clipboard, file, device or network use.
// Standalone timing repeats with the same checks as refined.cjs.
// node timing.cjs standaloneRoot chromium out.json selection.json
const pw=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),{createHash}=require('node:crypto');
const [root,engine,out,selection]=process.argv.slice(2);
const schedule=JSON.parse(fs.readFileSync(selection,"utf8"))[engine];
if(!root||!['chromium','webkit','firefox'].includes(engine)||!out||fs.existsSync(out))throw Error('Specify root, engine, fresh output');
const webkit=engine==='webkit';
const report={engine,offline:!webkit,proxyGuard:webkit,phase:'standalone-timing',external:0,sockets:0,errors:0,rows:[]};
const hash=source=>createHash('sha256').update(source).digest('hex');
const save=()=>fs.writeFileSync(out,JSON.stringify(report,null,1)+'\n');
async function run(browser,ed,form){
 const want=new Set(schedule[ed+":"+form]);
 if(!want.size)return;
 const row={ed,form,checks:{},cases:[]}; report.rows.push(row);
 const context=await browser.newContext({offline:!webkit,permissions:[],acceptDownloads:false,serviceWorkers:'block',viewport:{width:1040,height:760}});
 const source=path.resolve(root,ed,'release',form+'.html');
 const file=pathToFileURL(source).href;
 row.sha256=hash(fs.readFileSync(source));
 // WebKit route interception breaks local worker loads. Retain its dead loopback proxy.
 if(webkit)context.on('request',r=>{
   if(r.url().split('#')[0]!==file&&!/^blob:(null|file:\/\/)?\/[a-f0-9-]{36}$/i.test(r.url()))report.external++;
 });
 else await context.route('**/*',r=>r.request().url().split('#')[0]===file?r.continue():(report.external++,r.abort()));
 await context.routeWebSocket('**/*',r=>{report.sockets++;r.close()});
 await context.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:undefined}));
 const page=await context.newPage();
 page.setDefaultTimeout(18000);
 page.on('pageerror',()=>report.errors++);
 const key=k=>page.keyboard.press(k),loc=q=>page.locator(q),btn=name=>page.getByRole('button',{name,exact:true});
 const activate=async q=>{await (typeof q==='string'?loc(q):q).focus();await key('Enter')};
 const present=q=>loc(q).isVisible();
 const filled=async(q,v)=>{await loc(q).fill(v)};
 const snap=()=>page.evaluate(()=>{
  const a=document.activeElement,m=document.querySelector('dialog[open]');
  const body=!a||a===document.body;
  if(body)return {body:true,inDialog:false,named:false,usable:false};
  const r=a.getBoundingClientRect(),style=getComputedStyle(a);
  const visible=!!(r.width&&r.height&&style.visibility==='visible'&&style.opacity!=='0'&&!a.closest('[hidden],[inert],[aria-hidden=true]'));
  const named=!!(a.getAttribute('aria-label')||a.labels?.[0]?.textContent.trim()||a.textContent.trim()||a.getAttribute('title'));
  const usable=!a.matches(':disabled,[aria-disabled=true]')&&visible&&(a.tabIndex>=0||a.matches('summary'))&&(!m||m.contains(a));
  const onScreen=r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth;
  const center=a.contains(document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2));
  const namedIds=['hide','clear','show-draft','show-legacy-draft','showShare','show-original','show-shareA','show-verifyShare','reveal','session','restore','derive'];
  return {role:a.localName,id:namedIds.includes(a.id)?a.id:'other',body:false,usable,named,onScreen,center,inDialog:!!m?.contains(a),
    close:!!a.matches('dialog button[autofocus]')&&a.textContent.trim()==='Close',resume:!!a.closest('dialog[aria-label="Screen hidden"]')&&a.textContent.trim()==='Resume',
    header:a.closest('header')!==null};
 });
 let stage='launch',n=0;
 const test=(label,value)=>{row.checks[(++n)+' '+stage+' '+label]=!!value;};
 const checkFocus=(v,inside=false)=>v.named&&v.usable&&!v.body&&v.inDialog===inside;
 const focusSafe=async()=> {
   const sample=await snap();
   return checkFocus(sample)&&sample.role==='button';
 };
 const covered=async()=>{
   const hidden=await page.evaluate(()=>{
    if(document.querySelector('#qr-modal,canvas,#shareWords,#phrase,#legacy-output .lg-grid'))return false;
    const fields=document.querySelectorAll('textarea#words,.legacy textarea,#original,#verifyShare,#shareA,#shareB');
    return [...fields].every(a=>!a.value||!a.getClientRects().length||a.closest('[inert],[hidden]'));
   });
   if(!hidden)return false;
   // Only compare fields and accessibility data inside the harness. No string value is logged.
   const ax=await loc('body').ariaSnapshot();
   return page.evaluate(snapshot=>[...document.querySelectorAll('textarea#words,.legacy textarea,#original,#verifyShare,#shareA,#shareB')].every(a=>!a.value||!snapshot.includes(a.value)),ax);
 };
 const spot=async c=>{
   await loc('dialog[aria-label="Screen hidden"][open]').waitFor();
   const initial=await snap();test('Resume active',initial.resume&&checkFocus(initial,true));
   test('masked screen',await loc('main').evaluate(e=>e.hidden&&e.inert));
   if(!initial.resume)await btn('Resume').focus();
   await key('Enter');
   await loc('dialog[aria-label="Screen hidden"]').waitFor({state:'hidden'});
   const started=Date.now();
   c.samples=[];
   for(const when of [0,500,1250]){
    if(when)await page.waitForTimeout(Math.max(0,when+started-Date.now()));
    const obs=await snap();c.samples.push({at:Date.now()-started,...obs});
    test('focus '+when,checkFocus(obs)&&obs.role==='button'&&obs.onScreen);
    test('concealed '+when,await covered());
   }
   const name=await loc('body').ariaSnapshot();
   const named=await page.evaluate(snapshot=>{
     const current=document.activeElement;
     if(current.localName!=='button'||!current.textContent.trim())return false;
     return snapshot.includes('button "' + current.textContent.trim() + '"')||snapshot.includes('button "' + current.textContent.trim() + ' ');
   },name);
   test('role and accessible action',named);
   test('settled focus within viewport',c.samples.at(-1).center);
   const marker=await page.evaluateHandle(()=>document.activeElement);
   await key('Tab');c.next=await snap();
   await key('Shift+Tab');c.returned=await page.evaluate(e=>document.activeElement===e,marker);
   await key('Shift+Tab');c.previous=await snap();
   await key('Tab');c.back=await page.evaluate(e=>document.activeElement===e,marker);await marker.dispose();
   // Browser chrome may be reached at a tab boundary. Require an enabled, usable
   // destination or a return via the inverse key. Retain every browser transition.
   test('forward Tab',c.next.body?c.returned:checkFocus(c.next));
   test('reverse Tab',c.previous.body?c.back:checkFocus(c.previous));
   test('no disclosure on traversal',await covered());
 };
 const scenario=label=>{stage=label;const c={label};row.cases.push(c);return c};
 const qr=async(kind,open)=>{
   for(const action of ['hide']){
     const c=scenario(kind+'-'+action);
     const target=await open();
     await target.focus();test('opener focus',await focusSafe());
     await key('Enter');await loc('#qr-modal[open]').waitFor();
     const warning=await snap();
     test('warning focus',checkFocus(warning,true)&&warning.close);
     test('consent before QR',!await present('#qr-modal canvas'));
     {
       await key('Tab');await key('Tab');const atConsent=await loc('#qr-modal button.primary').evaluate(e=>e===document.activeElement);
       if(!atConsent){c.consentKeyboardFallback=true;await loc('#qr-modal button.primary').focus()}
       await key('Enter');await loc('#qr-modal canvas').waitFor();
       const reveal=await snap();test('reveal focus',checkFocus(reveal,true)&&reveal.close);
     }
     {
       await key('Tab');
       const hide=loc('#qr-modal button:nth-of-type(2)');
       if(!await hide.evaluate(e=>document.activeElement===e)){c.hideKeyboardFallback=true;await hide.focus()}
       await key('Enter');await spot(c);
     }
   }
   await activate('#clear');
 };
 const restoreOpen=async()=>{
   if(await present('#show-draft'))await activate('#show-draft');
   await activate('#reveal');
   await activate(page.getByText('Full-secret QR',{exact:true}));
   return btn('Open full-secret QR');
 };
 try{
   await page.goto(file);await loc('#hide').waitFor();
   row.start=await snap();
   const watch=form==='watch-only';
   if(!watch){
    for(const kind of ['restore','disguise']){
     if(!want.has('legacy-'+kind+'-hide'))continue;
     stage='legacy '+kind;await activate('#legacy');
     await loc('.legacy .lg-options select').first().selectOption(kind);
     if(kind==='disguise')await loc('.legacy textarea').first().fill('abandon '.repeat(11)+'about');
     await qr('legacy-'+kind,async()=>{
       if(await present('#show-legacy-draft'))await activate('#show-legacy-draft');
       await activate(btn('Reveal result'));await activate('#legacy-output details summary');
       return loc('#legacy-output details button');
     });
    }
    if(want.has('generated-hide')){
    stage='create';await activate('#create');
    if(await present('#agree')){await loc('#agree').check();await activate('#enter')}
    await page.selectOption('#network','testnet');await loc('#empty').check();await page.selectOption('#length','128');await page.selectOption('#method','physical');
    await loc('#review').check();await activate('#begin');
    for(const f of ['#first','#second'])await filled(f,'1234564326513'.repeat(5).slice(0,55));
    await activate('#generate');
    await qr('generated',restoreOpen);
    }
    if(want.has('restore-hide')){
    stage='restore';await activate('#restore');await filled('#words','abandon '.repeat(11)+'about');await loc('#empty').check();await activate('#derive');await loc('#reveal').waitFor();await qr('restore',restoreOpen);
    }
    if(want.has('share-hide')){
    stage='split';await activate('#split');await filled('#original','abandon '.repeat(11)+'about');await loc('#trust').check();await activate('#make');
    await qr('share',async()=>{await activate('#showShare');return loc('#shareQR')});
    }
    if(want.has('reconstructed-hide')){
    stage='combine';await activate('#split');await filled('#original','abandon '.repeat(11)+'about');await loc('#trust').check();await activate('#make');
    const shares=[];
    for(let i=0;i<2;i++){
      await activate('#showShare');shares.push(await loc('#shareWords').textContent());
      await filled('#verifyShare',shares[i]);await activate('#nextShare');
    }
    await activate('#drill');await page.selectOption('#threshold','2');await page.selectOption('#profile',{index:1});
    await filled('#shareA',shares[0]);await filled('#shareB',shares[1]);shares.length=0;await activate('#combine');
    await loc('#empty').check();await activate('#derive');await loc('#reveal').waitFor();await qr('reconstructed',restoreOpen);
    }
   }
   stage='ordinary';
   if(!watch)await activate('#restore');
   const q=watch?'#xpub':'#words';
   for(const state of ['empty','public','repeated','header']){
    if(!want.has(state))continue;
    const c=scenario(state);
    if(state==='empty')await filled(q,'');
    if(state==='public'){
      if(watch)await activate(btn('Load public BIP84 example'));else await filled(q,'abandon '.repeat(11)+'about');
    }
    if(state==='header')await activate('#hide');else{
      if(await present('#show-draft'))await activate('#show-draft');
      await loc(q).focus();await key('Escape');
    }
    await spot(c);
    if(state==='header')test('preserve header button',c.samples.at(-1).id==='hide');
   }
   // A private draft can expose both a transient autocomplete choice and a field-specific Edit button.
   // Neither may retain focus or expose its label after the draft has been concealed.
   if(!watch)for(const state of ['word-choice','word-edit']){
    if(!want.has(state))continue;
    const c=scenario(state);
    if(await present('#show-draft'))await activate('#show-draft');
    await filled('#words','');
    await loc('#words').pressSequentially(state==='word-choice'?'zebr':'qxxq');
    const item=loc(state==='word-choice'?'.word-choice':'#word-edit').first();
    await item.focus();
    test('button initially focused',await item.evaluate(e=>document.activeElement===e));
    await key('Escape');
    await spot(c);
    test('no hidden button focus',c.samples.every(s=>s.id==='show-draft'));
    test('concealed controls absent',!await present('#word-check'));
   }
   await activate('#clear');
   for(const state of ['removed','disabled','replaced','rerouted']){
    if(!want.has(state))continue;
    const c=scenario(state);
    await activate('#hide');
    // Controlled post-hide DOM substitutions, retained only for this isolated case.
    await page.evaluate(state=>{
      const old=document.getElementById('hide');
      if(state==='removed')old.remove();
      if(state==='disabled')old.disabled=true;
      if(state==='replaced')old.replaceWith(old.cloneNode(true));
      if(state==='rerouted')document.querySelector('main').replaceChildren();
    },state);
    await spot(c);
    if(state==='replaced')test('replacement reached',c.samples.at(-1).id==='hide');
    if(state==='removed'||state==='disabled')test('unavailable skipped',c.samples.at(-1).id!=='hide');
    await page.reload();
   }
   if(want.has('empty-after-mode-change')||want.has('derive-then-escape')){
   stage='fresh conditions';
   await page.goto(file);
   if(!watch){
    // Enter and leave the private practice mode, returning to an empty editor.
    await activate('#session');
    if(await present('#agree')){await loc('#agree').check();await activate('#enter')}
    await activate('#restore');
    await loc('#words').focus();await key('Escape');await spot(scenario('empty-after-mode-change'));
    await activate('#session');await activate('#restore');
    await filled('#words','abandon '.repeat(11)+'about');await loc('#empty').check();
   }else await activate(btn('Load public BIP84 example'));
   // Interrupt a local derivation without waiting for the worker to return.
   await activate('#derive');await key('Escape');await spot(scenario('derive-then-escape'));
   await activate('#clear');
   }
   if(want.has('automatic-idle')){
   stage='idle';await page.clock.install();await page.reload();
   if(!watch)await activate('#restore');
   await loc(q).focus();await page.clock.fastForward(602000);
   await spot(scenario('automatic-idle'));
   await activate('#clear');
   }
   test('all requested cases', [...want].every(label=>row.cases.some(c=>c.label===label)));
   row.complete=true;
 }catch(e){
   row.interrupted={stage,type:e.name,line:+(e.stack?.match(/timing.cjs:(\d+)/)?.[1]||0)};
 }finally{await context.close();save()}
}
(async()=>{
 const browser=await pw[engine].launch({headless:true,...webkit?{proxy:{server:'http://127.0.0.1:1'}}:{}});
 report.version=browser.version();
 try{for(const ed of ['B2','B3','B4'])for(const form of ['expert','workbench','watch-only']){
   await run(browser,ed,form);
 }}finally{await browser.close();save()}
})().catch(e=>{report.interrupted=e.name;save();process.exitCode=1});
