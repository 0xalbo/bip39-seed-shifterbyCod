// Run under Linux with an isolated local browser and disposable public examples only.
'use strict';
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url'), {execFileSync}=require('node:child_process');
const {chromium,firefox}=require('playwright');
const pub=JSON.parse(execFileSync(process.env.OFFLINE_PYTHON,['-I','-B',path.join(__dirname,'vectors.py'),'--pipe-to-test'],{stdio:['ignore','pipe','ignore']}));
const [root,stage,out]=process.argv.slice(2);
if (!['R1','R2'].includes(stage)||fs.existsSync(out))throw Error('Use the R1 or R2 stage and a fresh output file');
const results={stage,runs:[]}, updates=()=>fs.writeFileSync(out,JSON.stringify(results,null,2)+'\n');
async function test(browser,edition,form,run){
 const meta={engine:browser.browserType().name(),build:browser.version(),edition,form,run,requests:0,errors:0,unexpected:0,checked:0,matched:0,checks:{},states:{},complete:false};
 results.runs.push(meta);
 const file=path.resolve(root,edition,'release',form+'.html'),url=pathToFileURL(file).href;
 const ctx=await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,permissions:[]});ctx.setDefaultTimeout(15000);
 await ctx.route('**/*',route=>{if((route.request().url().startsWith("blob:null/")&&["script","xhr"].includes(route.request().resourceType())) || route.request().url().split('#')[0]===url)return route.continue();meta.requests++;return route.abort()});
 await ctx.routeWebSocket('**/*',ws=>{meta.requests++;return ws.close()});
 const page=await ctx.newPage();
 page.on('pageerror',()=>meta.errors++);page.on('dialog',async d=>{meta.unexpected++;await d.dismiss()});
 page.on('download',async d=>{meta.unexpected++;await d.cancel()});
 const loc=id=>page.locator(id),rows=loc('.address'),ref=loc('[data-reference-state]'),submit=loc('#derive');
 const check=(name,b)=>{if(Object.hasOwn(meta.checks,name))throw Error('duplicate');meta.checks[name]=!!b};
 const base=pub.samples[12],two=base.rows.slice(0,2),[a,b,c]=base.rows.map(r=>r.address);
 let phase='startup';
 async function compare(id,source,x,y,state,expected=two){
  phase=id;
  if((await loc('#source').inputValue())!==source)await loc('#source').selectOption(source);
  await loc('#reference').fill(x);await loc('#reference2').fill(y);
  check(id+' reset',!(await rows.count())&&!(await ref.count())&&!(await loc('#reveal').count()));
  await submit.click();
  await loc('[data-reference-state],.fault').first().waitFor();
  if(!(await ref.count())){meta.states[id]='fault';check(id,state==='fault'&&!(await rows.count()));return}
  meta.states[id]=await ref.getAttribute('data-reference-state');check(id,meta.states[id]===state);
  const act=await rows.evaluateAll(nodes=>nodes.map(n=>[n.querySelector('code').textContent,n.querySelector('strong').textContent]));
  let matched=expected.filter((v,i)=>v.path===act[i]?.[0]&&v.address===act[i]?.[1]).length;
  meta.checked+=expected.length;meta.matched+=matched;check(id+' references',matched===expected.length&&act.length===matched);
  if(['mismatch','pending','checksum'].includes(state)){
    check(id+' guard',!(await loc('#reveal,.address details').count())&&!(await page.getByText('Watch-only exports',{exact:true}).count()));
  }else check(id+' reveal enabled',await loc('#reveal').isVisible());
 }
 try{
  await page.goto(url+'#restore');await loc('#words').waitFor();check('public demo',await loc('#words').inputValue()===base.input);
  await loc('#empty').check();
  await compare('no references','practice','','','unverified');
  await compare('rehearsal match','practice',a,b,'rehearsal');
  await compare('rehearsal wrong second','practice',a,c,'mismatch');
  await compare('rehearsal incomplete','practice',a,'','pending');
  await compare('corrected rehearsal','practice',a,b,'rehearsal');
  await compare('single match','trusted',a,'','partial');
  await compare('trusted match','trusted',a,b,'matched');
  await compare('trusted failed','trusted',a,c,'mismatch');
  await compare('missing reference','trusted',a,'','pending');
  await compare('failed trusted then rehearsal','practice',a,b,'pending');
  await compare('corrected trusted','trusted',a,b,'matched');
  await compare('validation error','trusted','',b,'fault');
  await compare('corrected after validation','trusted',a,b,'matched');
  const guide=fs.readFileSync(path.resolve(root,edition,'START-HERE.txt'),'utf8').replace(/\s+/g,' ');
  meta.unqualified=/A failed pair requires a fresh trusted pair\./.test(guide);
  check('guide matches behavior',!meta.unqualified&&/failed trusted comparison|trusted comparison fails/i.test(guide));
  meta.complete=true;
 }catch(e){meta.interrupted={phase,kind:e.name,line:Number(e.stack?.match(/pairs.cjs:(\d+):/)?.[1]||0)}}
 finally{await ctx.close();check('boundaries',!meta.requests&&!meta.errors&&!meta.unexpected);
 meta.failures=Object.keys(meta.checks).filter(k=>!meta.checks[k]);updates();
 console.log(meta.build,edition,form,run,meta.interrupted||'',meta.failures.join(', '),meta.checked,meta.matched)}
}
(async()=>{
 for(const engine of [firefox,chromium]){
 const browser=await engine.launch({headless:true,args:engine===chromium?['--disable-background-networking','--disable-component-update','--disable-sync','--disable-extensions','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND']:[]});
 try{for(const edition of ['B2','B3','B4'])for(let run=1;run<=(edition==='B2'?2:1);run++)await Promise.all(['expert','workbench'].map(f=>test(browser,edition,f,run)))}
 finally{await browser.close()}
 }
 if(results.runs.some(x=>!x.complete||x.failures.length))process.exitCode=1;
})().catch(()=>{console.log('Offline session could not complete');process.exitCode=2});
