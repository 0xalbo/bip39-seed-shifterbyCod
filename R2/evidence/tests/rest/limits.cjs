// Additional planned REST-02 boundary checks. Public fixtures, guarded offline contexts.
// Wrapper prevents accidental console logging of inputs or application values.
'use strict';
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url'), {execFileSync}=require('node:child_process');
const {chromium,firefox}=require('playwright');
const v=JSON.parse(execFileSync(process.env.OFFLINE_PYTHON,['-I','-B',path.join(__dirname,'limits.py'),'--pipe-to-test'],{stdio:['ignore','pipe','ignore']}));
const [root,stage,out]=process.argv.slice(2);
if (!['R1','R2'].includes(stage)||fs.existsSync(out))throw Error('Use the R1 or R2 stage and a fresh output file');
const results={stage,versions:v.versions,runs:[]}, updates=()=>fs.writeFileSync(out,JSON.stringify(results,null,2)+'\n');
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
 let phase='load',scenario='REST-02';
 const check=(name,b)=>assert(scenario+' '+name,b);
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
  const limit=2147483647, rangeStart=limit-19;
  await input({empty:true});
  await probe('BIP86 change endpoint',{script:'86',network:'testnet',change:1,account:limit,index:rangeStart,count:20},v.taproot);
  await probe('BIP86 overflow',{index:rangeStart+1},null);
  await probe('EVM address endpoint',{script:'evm',account:limit,index:rangeStart},v.standard);
  await probe('EVM address overflow',{index:rangeStart+1},null);
  await probe('EVM account endpoint',{script:'evm-account',account:rangeStart},v.accounts);
  await probe('EVM account overflow',{account:rangeStart+1},null);
  meta.complete=true;
 }catch(e){meta.interrupted={scenario,phase,kind:e.name,line:[...e.stack.matchAll(/limits.cjs:(\d+):/g)].map(m=>Number(m[1]))}}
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
