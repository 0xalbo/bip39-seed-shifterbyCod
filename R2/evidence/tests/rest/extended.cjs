// Development equivalents of REST, EXP, CLASSIC and PAIR. Public fixtures, guarded offline contexts.
// Wrapper prevents accidental console logging of inputs or application values.
'use strict';
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url'), {execFileSync}=require('node:child_process');
const {chromium,firefox}=require('playwright');
const v=JSON.parse(execFileSync(process.env.OFFLINE_PYTHON,['-I','-B',path.join(__dirname,'reference.py'),'--pipe-to-test'],{stdio:['ignore','pipe','ignore']}));
const [root,stage,out]=process.argv.slice(2);
if (!['R1','R2'].includes(stage)||fs.existsSync(out))throw Error('Use the R1 or R2 stage and a fresh output file');
const results={stage,versions:v.versions,runs:[]}, updates=()=>fs.writeFileSync(out,JSON.stringify(results,null,2)+'\n');
const [a,b,c]=v.receive.map(r=>r.address),two=v.receive.slice(0,2),classic='B2',word=v.samples[0].text;
async function test(browser,edition,form){
 const meta={engine:browser.browserType().name(),build:browser.version(),edition,form,requests:0,errors:0,unexpected:0,checked:0,matched:0,checks:{},cases:{},complete:false};
 results.runs.push(meta);
 const file=path.resolve(root,edition,'release',form+'.html'),url=pathToFileURL(file).href;
 const ctx=await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,permissions:[]});ctx.setDefaultTimeout(30000);
 await ctx.route('**/*',route=>{if(route.request().url().split('#')[0]===url)return route.continue();meta.requests++;return route.abort()});
 await ctx.routeWebSocket('**/*',ws=>{meta.requests++;return ws.close()});
 const page=await ctx.newPage();
 page.on('pageerror',()=>meta.errors++);page.on('dialog',async d=>{meta.unexpected++;await d.dismiss()});
 page.on('download',async d=>{meta.unexpected++;await d.cancel()});
 const loc=id=>page.locator(id),assert= (name,b)=>{if(Object.hasOwn(meta.checks,name))throw Error('duplicate assertion');meta.checks[name]=!!b};
 let phase='load',scenario='REST-01';
 const check=(name,b)=>assert(scenario+' '+name,b);
 const accountRows=rs=>rs.map(r=>({path:'account/'+r.path.split('/').slice(-2).join('/'),address:r.address}));
 async function input(changes){
  return page.evaluate(data=>{
   for(const [id,value] of Object.entries(data)){
    const el=document.querySelector('#'+id);if(!el||el.disabled)throw Error('control not active');
    if(el.type==='checkbox'){if(el.checked!==value)el.click();continue}
    if(document.querySelector('details:not([open]) #'+id))el.closest('details').open=true;
    el.value=String(value);if(el.value!==String(value))throw Error('inconsistent value');
    el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));
   }
   return !document.querySelector('.address,[data-reference-state],#reveal')
  },changes);
 }
 async function probe(label,data,expected,opts={}){
  phase=label;
  if(meta.lastScenario!==scenario){meta.lastScenario=scenario;updates()}
  if(data)check(label+' reset',await input(data));
  const clicked=await page.evaluate(action=>{
    const b=action?Array.from(document.querySelectorAll('button')).find(e=>e.textContent.includes(action)):document.querySelector('#derive');
    if(!b)throw Error('missing action');
    if(b.disabled)return false;
    b.click();return true;
  },opts.action);
  if(clicked){
   await page.waitForFunction(({first,action})=>{
    const fault=document.querySelector('.fault');
    if(fault && fault.offsetWidth)return true;
    const addr=document.querySelector('.address strong');
    if(!addr)return false;
    return !action||addr.textContent===first
   },{first:expected?.[0]?.address,action:opts.action});
  }
  const actual=await page.evaluate(()=>{
    const rx=document.querySelector('[data-reference-state]');
    const fault=document.querySelector('.fault');
    return {
      rows:Array.from(document.querySelectorAll('.address'),r=>({path:r.querySelector('code').textContent,address:r.querySelector('strong').textContent})),
      state:rx?.dataset.referenceState,warning:/without a checksum/.test(rx?.textContent||''),
      withheld:!document.querySelector('#reveal,.address details')&&![...document.querySelectorAll('summary')].some(e=>e.textContent==='Watch-only exports'),
      masked:document.querySelector('#pass')?.type==='password',
      rejected:!!(fault?.offsetWidth && !/worker failed|timed out/i.test(fault.textContent))||!!(document.querySelector('#derive:disabled')&&document.querySelector('#word-status')?.textContent)
    }
  });
  if(!expected){check(label,actual.rows.length===0&&actual.rejected);return}
  const m=expected.reduce((acc,r,i)=>acc+Number(actual.rows[i]?.path===r.path&&actual.rows[i]?.address===r.address),0);
  meta.checked+=expected.length;meta.matched+=m;
  let stat=meta.cases[scenario]??={checked:0,matched:0};stat.checked+=expected.length;stat.matched+=m;
  check(label,actual.rows.length===expected.length&&m===expected.length);
  if(opts.state)check(label+' status',Array.isArray(opts.state)?opts.state.includes(actual.state):opts.state===actual.state);
  if(opts.masked)check(label+' remask',actual.masked);
  if(opts.warning)check(label+' warning',actual.warning);
  if(opts.guard)check(label+' guard',actual.withheld);
 }
 async function start(route){
  await page.goto('about:blank');await page.goto(url+'#'+route);await loc('#derive').waitFor();
 }
 try{
  await start('restore');
  await probe('no explicit consent',{words:word},null);
  await input({empty:true});
  for(const s of v.samples){
    const n=s.text.split(' ').length;
    const invalid=s.text.split(' ').fill('abandon').join(' ');
    for(const [mode,valid] of [['words',s.text],['hex',s.hex],['binary',s.binary]]){
      const prefix=n+' '+mode;
      await probe(prefix,{inputMode:mode,words:valid},s.rows);
      if(mode==='words'){
       await probe(prefix+' checksum',{words:invalid},null);
       await probe(prefix+' unknown',{words:valid.replace(/^\w+/,'zzzz')},null);
       await probe(prefix+' incomplete',{words:valid.split(' ').slice(1).join(' ')},null);
      }else{
       await probe(prefix+' malformed',{words:valid.slice(1)+'z'},null);
       await probe(prefix+' short',{words:valid.slice(1)},null);
      }
    }
  }
  await probe('case',{inputMode:'words',words:word.toUpperCase()},edition===classic?null:two);
  await probe('whitespace',{words:'  '+word.replaceAll(' ','  \t\n')+' '},two);
  await input({words:word,empty:false});
  for(let i=0;i<v.passes.length;i++){
   const s=v.passes[i];await input({pass:s.test});
   if(edition!==classic)await loc('#showPass').evaluate(b=>b.click());
   await probe('NFKD '+i,null,s.rows,{masked:true});
  }
  if(edition!==classic){
    scenario='PAIR-01';
    await loc('#showPass').evaluate(b=>b.click());
    check('manual reveal',await loc('#pass').getAttribute('type')==='text');
    await page.waitForTimeout(15600);
    check('clock remask',await loc('#pass').getAttribute('type')==='password');
    await loc('#showPass').evaluate(b=>b.click());
    await page.evaluate(()=>window.dispatchEvent(new Event('blur')));
    check('blur remask',await loc('#pass').getAttribute('type')==='password');
  }
  await input({empty:true});
  scenario='REST-02';
  for(const kind of ['44','49','84','86']){
   await probe(kind+' main',{script:kind,network:'mainnet',account:0,change:0,index:0,count:2},v.profiles[kind].main);
   await probe(kind+' test',{network:'testnet',account:2,change:1,index:3,count:5},v.profiles[kind].test);
  }
  await input({network:'mainnet',account:0,change:0,index:0});
  for(const kind of ['evm','evm-account','evm-legacy'])await probe(kind,{script:kind},v.profiles[kind].main);
  await probe('last legal index',{script:'84',index:2147483647,count:1},v.last);
  await probe('overflow',{count:2},null);
  await input({index:0,count:2});
  scenario='REST-03';
  await probe('truncated',{reference:a.slice(1),reference2:b,source:'trusted'},two,{state:'mismatch',guard:true});
  await probe('malformed',{reference:'x',reference2:b},two,{state:'mismatch',guard:true});
  await probe('retry empty',{reference:'',reference2:''},two,{state:'pending',guard:true});
  await probe('clean pair',{reference:a,reference2:b},two,{state:'matched'});
  check('network edit',await input({network:'testnet'}));await input({network:'mainnet'});
  scenario=edition===classic?'CLASSIC-01':'PAIR-01';
  check('second path availability',!!(await loc('#referencePath2').count())===(edition!==classic));
  if(edition===classic)check('consecutive guidance',/consecutive paths?/.test(await loc('body').innerText()));
  const canonical=edition===classic?{state:'mismatch',guard:true}:{state:'matched'};
  for(const [key,x] of [['upper',a.toUpperCase()],['outside spaces',' '+a+' '],['mixed','BC'+a.slice(2)]]){
   await probe(key,{reference:x,reference2:b},two,key==='mixed'?{state:'mismatch',guard:true}:canonical);
   await probe(key+' canonical',{reference:a,reference2:b},two,{state:'matched'});
  }
  if(edition===classic)await probe('nonconsecutive',{count:5,reference:a,reference2:c},v.receive.slice(0,5),{state:'mismatch',guard:true});
  else{
    await probe('nonconsecutive',{count:5,referencePath2:2,reference:a,reference2:c},v.receive.slice(0,5),{state:'matched'});
    await probe('outside range',{count:2},null);await input({referencePath2:1});
  }
  await probe('wrong branch',{count:2,change:1,reference:a,reference2:b},v.change.slice(0,2),{state:'mismatch',guard:true});
  await probe('change pair',{reference:v.change[0].address,reference2:v.change[1].address},v.change.slice(0,2),{state:'matched'});
  const evm=v.profiles.evm.main.slice(0,2),[ea,eb]=evm.map(r=>r.address);
  await probe('lowercase EVM',{change:0,script:'evm',reference:ea.toLowerCase(),reference2:eb},evm,{...canonical,warning:edition!==classic});
  await probe('bad EVM checksum',{reference:ea.replace(/[A-F]/,m=>m.toLowerCase())},evm,{state:['mismatch','checksum'],guard:true});
  await probe('restored EVM',{reference:ea,reference2:eb},evm,{state:'matched'});
  if(form==='expert'){
    scenario='EXPERT-01';
    await input({script:'84',reference:'',reference2:''});
    for(let i=0;i<v.exact.length;i++){
      const ex=v.exact[i],fields={script:ex.kind,count:ex.rows.length,custom:ex.rows[0].path};
      if(ex.kind!=='evm')fields.network=ex.network;
      await probe('exact '+i,fields,ex.rows);
    }
    const bad=['m','m/','m//0','m/00','m/0x','m/0h','M/1','m/1/','m/-1','m/2147483648','m/2147483647','m/0/1/2/3/4/5/6/7/8/9/10',"m/0''"];
    for(let i=0;i<bad.length;i++)await probe('bad path '+i,{custom:bad[i],count:2},null);
    await input({custom:'',index:0,account:0,count:2});
    for(const [k,args] of [['index',['01','2147483648','1.1','-1']],['account',['2147483648','1a','-1']]]){
      for(let i=0;i<args.length;i++)await probe(k+' invalid '+i,{[k]:args[i]},null);
      await input({[k]:0});
    }
    await probe('corrected account and branch',{account:1,index:5,change:1},v.branch);
  }
  scenario='EXP-01';phase='explore';
  await start('explore');await page.getByText('Load public BIP84 example',{exact:true}).click();
  await probe('example',{count:5},accountRows(v.receive.slice(0,5)));
  await probe('next',null,accountRows(v.receive.slice(5)),{action:'Next page'});
  await probe('previous',null,accountRows(v.receive.slice(0,5)),{action:'Previous page'});
  await probe('offset change',{change:1,index:3,count:2},accountRows(v.change.slice(3,5)));
  await probe('wrong account',{account:1},null);await probe('bad key',{account:0,xpub:'invalid'},null);
  await input({change:0,index:0});
  for(const x of v.accounts)for(let i=0;i<3;i++)await probe(x.network+' '+x.kind+' format '+i,{network:x.network,script:x.kind,xpub:x.inputs[i]},i===2?x.rows:accountRows(x.rows));
  await loc('#seedMode').click();await loc('#agree').check();await loc('#enter').click();
  await loc('#words').waitFor();check('mode clear',!(await loc('.address').count())&&!(await loc('#xpub').count()));
  await loc('#words').evaluate((f,w)=>{const ev=new Event('paste',{bubbles:true,cancelable:true});Object.defineProperty(ev,'clipboardData',{value:{getData:()=>w}});f.dispatchEvent(ev)},word.replaceAll(' ','\r\n'));
  check('public paste',(await loc('#words').inputValue())===word);
  await probe('seed pair',{source:'trusted',reference:a,reference2:b,empty:true,count:5},v.receive.slice(0,5),{state:'matched'});
  await probe('seed next',null,v.receive.slice(5),{action:'Next page'});
  await probe('seed previous',null,v.receive.slice(0,5),{action:'Previous page'});
  await probe('seed mismatch',{reference:a,reference2:c},v.receive.slice(0,5),{state:'mismatch',guard:true});
  await probe('seed correction',{reference:a,reference2:b},v.receive.slice(0,5),{state:'matched'});
  await probe('seed overflow',{index:2147483647},null);
  await probe('seed checksum',{index:0,words:Array(12).fill('abandon').join(' ')},null);
  await probe('seed return',{words:word},v.receive.slice(0,5),{state:'matched'});
  await loc('#publicMode').click();check('back to public',!(await loc('#words').count())&&!(await loc('.address').count()));
  meta.complete=true;
 }catch(e){meta.interrupted={scenario,phase,kind:e.name,line:[...e.stack.matchAll(/extended.cjs:(\d+):/g)].map(m=>Number(m[1]))}}
 finally{
  await ctx.close();assert('boundaries',!meta.requests&&!meta.errors&&!meta.unexpected);
  meta.failures=Object.keys(meta.checks).filter(k=>!meta.checks[k]);updates();
  console.log(meta.build,edition,form,meta.interrupted||'',meta.failures.join(', '),meta.checked,meta.matched)
 }
}
(async()=>{
 for(const engine of process.env.ENGINE==='chromium'?[chromium]:process.env.ENGINE==='firefox'?[firefox]:[chromium,firefox]){
  const browser=await engine.launch({headless:true,args:engine===chromium?['--disable-background-networking','--disable-component-update','--disable-sync','--disable-extensions','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND']:[]});
  try{for(const edition of process.env.PILOT?['B2','B4']:['B2','B3','B4'])await Promise.all((process.env.PILOT?['expert']:['expert','workbench']).map(f=>test(browser,edition,f)))}
  finally{await browser.close()}
 }
 if(results.runs.some(x=>!x.complete||x.failures.length))process.exitCode=1;
})().catch(()=>{console.log('Offline session could not complete');process.exitCode=2});
