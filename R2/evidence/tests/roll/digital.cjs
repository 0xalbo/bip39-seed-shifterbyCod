'use strict';
// Only disposable digital draws, never persisted. Counts or booleans only.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {chromium,webkit}=require('playwright');
const [app,fixtures,phase,output]=process.argv.slice(2);
if(!app || !fixtures || !['baseline','targeted','packaged'].includes(phase) || !output || fs.existsSync(output))throw Error('Usage: node digital.cjs APP_ROOT FIXTURES baseline|targeted|packaged NEW_OUTPUT.json');
const report={phase,rows:[],engines:[],exceptions:0,external:0,sockets:0};
const checkpoint=()=>fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
async function run(browser,engine,edition,form){
 const row={edition,form,engine,tests:{}};
 const flex=edition==='B4'&&form==='expert';
 const url=pathToFileURL(path.resolve(app,edition,'release',form+'.html')).href;
 const c=await browser.newContext({offline:engine!=='WebKit',permissions:[],serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce',viewport:{width:360,height:800}});
 await c.route('**/*',r=>{if(r.request().url()===url)return r.continue();report.external++;return r.abort()});
 await c.routeWebSocket('**/*',s=>{report.sockets++;s.close()});
 const p=await c.newPage();p.setDefaultTimeout(8000);
 p.on('pageerror',()=>report.exceptions++);p.on('websocket',()=>report.sockets++);
 report.rows.push(row);
 const click=id=>p.locator('#'+id).click();
 const named=name=>p.getByRole('button',{name,exact:true}).click();
 const check=(label,ok)=>{row.tests[label]=!!ok;if(!ok)throw Error('assertion')};
 const visible=()=>p.evaluate(()=>['code.rolls','.die'].every(s=>{const n=document.querySelector(s);return !!n&&n.getClientRects().length>0&&/[1-6]/.test(n.innerText)}));
 const closed=()=>p.evaluate(()=>['code.rolls','.die'].every(s=>{const n=document.querySelector(s);return !!n&&!n.getClientRects().length&&!n.textContent})&&document.querySelector('#review-digital')?.getAttribute('aria-expanded')==='false');
 const value=()=>p.evaluate(()=>document.querySelector('code.rolls').innerText.replace(/\s/g,''));
 const hide=async()=>{await click('hide');await named('Resume')};
 try{
 row.stage='enter';await p.goto(url);await click('create');
 if(await p.isVisible('#agree')){await p.check('#agree');await click('enter')}
 await p.selectOption('#length','128');await p.selectOption('#method','digital');
 await p.check('#empty');await p.check('#review');await click('begin');await p.waitForSelector('#batch');
 await named('Roll once');row.stage='display';
 const first=await value();check('initial',await visible()&&first.length===1);
 await hide();
 if(phase==='baseline')check('visibleAfterResume',await visible());
 else {
  check('concealed',await closed());await click('review-digital');
  check('explicit_reveal',await visible()&&first===await value());
  await click('review-digital');check('explicit_mask',await closed());
  await click('review-digital');await hide();check('resume_again',await closed());
  row.stage='append';
  if(flex)await p.fill('#add-count','54');
  await click('batch');check('new_draw_no_redisplay',await closed());
  await click('review-digital');const all=await value();
  check('preserved',await visible()&&all.length===55&&all.startsWith(first));
  await p.evaluate(()=>window.dispatchEvent(new Event('blur')));check('blur',await closed());
  await click('copy-digital');await click('cancel-roll-copy');check('cancel_copy',await closed());
  await click('copy-digital');await hide();check('copy_reset',await closed()&&!await p.isVisible('#confirm-roll-copy'));
  row.stage='timer';
  await p.evaluate(()=>{
   const set=window.setTimeout;
   window.setTimeout=(fn,ms,...args)=>{
    if(ms!==30000)return set.call(window,fn,ms,...args);
    window.expireReview=fn;return -1;
   };
  });
  await click('review-digital');check('timer_open',await visible());
  await p.evaluate(()=>window.expireReview());check('timer_closed',await closed());
  await click('review-digital');await p.evaluate(()=>window.dispatchEvent(new Event('beforeprint')));
  check('simulated_preprint',await closed());
  row.stage='generate';check('enabled',await p.isEnabled('#generate'));
  await click('generate');await p.waitForFunction(()=>!document.querySelector('#batch'));
  check('generation_or_uniform_rejection',await p.isVisible('#reveal')||await p.getByText('Batch rejected',{exact:true}).isVisible());
  await click('clear');check('clear',!await p.locator('#digital-record,#review-digital,#reveal').count());
  row.stage='source denial';
  await click('create');
  if(await p.isVisible('#agree')){await p.check('#agree');await click('enter')}
  await p.selectOption('#length','128');await p.selectOption('#method','digital');
  await p.check('#empty');await p.check('#review');await click('begin');await p.waitForSelector('#batch');
  // Only throw a simulated source error after entering the dice screen.
  await p.evaluate(()=>{window.denials=0;Object.defineProperty(crypto,'getRandomValues',{value:()=>{window.denials++;throw new Error('Synthetic source failure')}})});
  await named('Roll once');
  check('simulated_source_failure',await p.evaluate(()=>window.denials>0)&&await p.isDisabled('#batch')&&await p.isDisabled('#generate')&&!await visible());
  await click('clear');
 }
 row.complete=true;delete row.stage;
 }catch(e){row.error=e.name;row.complete=false}finally{await c.close();checkpoint()}
}
(async()=>{
 for(const [engine,driver] of [['Playwright Chromium',chromium],['WebKit',webkit]]){
  const b=await driver.launch({headless:true});report.engines.push({engine,version:b.version()});
  try{for(const ed of ['B2','B3','B4'])await Promise.all(['expert','workbench'].map(form=>run(b,engine,ed,form)))}
  finally{await b.close()}
 }
 const rows=report.rows;
 report.total=rows.flatMap(x=>Object.values(x.tests)).length;
 report.pass=rows.flatMap(x=>Object.values(x.tests)).filter(Boolean).length;
 const failed=rows.filter(x=>!x.complete);checkpoint();
 console.log(phase,report.pass,report.total,report.exceptions,report.external,report.sockets,failed.map(x=>[x.edition,x.form,x.stage,x.error]));
 if(report.exceptions||report.external||report.sockets||failed.length||rows.length!==12)process.exitCode=1;
})().catch(e=>{checkpoint();console.error(e.name);process.exitCode=1});
