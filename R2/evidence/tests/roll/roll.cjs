'use strict';
// User-supplied fixtures are intentionally predictable. Never pass live records.
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');
const {chromium,webkit}=require('playwright');
const [app,fixtures,phase,output]=process.argv.slice(2);
if(!app || !fixtures || !['baseline','targeted','packaged'].includes(phase) || !output || fs.existsSync(output)) throw Error('Usage: node roll.cjs APP_ROOT FIXTURES baseline|targeted|packaged NEW_OUTPUT.json');
const read=n=>fs.readFileSync(path.join(fixtures,n+'.txt'));
const origin=read('initial-55').toString('ascii'), valid=read('replacement-55').toString('ascii');
if(![origin,valid].every(a=>/^[1-6]{55}$/.test(a)) || origin===valid)throw Error('Bad fixture');
const report={phase,rows:[],engines:[],exceptions:0,external:0,sockets:0};
const checkpoint=()=>fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
async function run(browser,engine,edition,form,source){
 const row={edition,form,source,engine,trials:[],tests:{}};
 const flex=edition==='B4'&&form==='expert'&&source==='physical';
 const url=pathToFileURL(path.resolve(app,edition,'release',form+'.html')).href;
 const c=await browser.newContext({offline:engine!=="WebKit",permissions:[],serviceWorkers:'block',acceptDownloads:false,viewport:{width:840,height:900}});
 await c.route('**/*',r=>{if(r.request().url()===url)return r.continue();report.external++;return r.abort()});
 await c.routeWebSocket('**/*',s=>{report.sockets++;s.close()});
 const p=await c.newPage();
 p.setDefaultTimeout(8000);p.on('pageerror',()=>report.exceptions++);p.on('websocket',()=>report.sockets++);
 report.rows.push(row);
 const click=id=>p.locator('#'+id).click();
 const check=(label,ok)=>{row.tests[label]=!!ok;if(!ok)throw Error('assertion')};
 const fill=async(a=origin,b=a)=>{await p.fill('#first',a);if(b)await p.fill('#second',b)};
 const pair=(a,b)=>p.evaluate(([a,b])=>document.getElementById('first').value===a&&document.getElementById('second').value===b&&document.getElementById('file').value==='', [a,b]);
 const upload=(buf,name='test.txt')=>p.setInputFiles('#file',{name,mimeType:'text/plain',buffer:Buffer.from(buf)});
 const suspended=async(buf=valid)=>{await upload(buf,'delay.txt');await p.waitForFunction(()=>window.releases.length>0)};
 const resume=()=>p.evaluate(async()=>{await window.releases.shift()();await new Promise(r=>setTimeout(r,25))});
 const closed=()=>p.evaluate(()=>{const by=id=>document.getElementById(id);return by('dice-review-panel').hidden&&by('dice-review-panel').childElementCount===0&&['first','second'].every(side=>by(side).type==='password'&&by('review-'+side).getAttribute('aria-expanded')==='false')});
 const reviewed=async(side,record)=>p.evaluate(([side,record])=>{const el=document.querySelector('#dice-review-panel:not([hidden]) .roll-value');return !!el&&el.textContent.replace(/\s/g,'')===record&&document.getElementById('review-'+side).getAttribute('aria-expanded')==='true'},[side,record]);
 const begin=async()=>{
  await click('create');
  if(await p.isVisible('#agree')){await p.check('#agree');await click('enter')}
  await p.selectOption('#length','128');await p.selectOption('#method',source);
  await p.check('#empty');await p.check('#review');await click('begin');await p.waitForSelector('#first');
 };
 try{
 row.stage='enter';
 await p.goto(url);
 await p.evaluate(()=>{
  window.releases=[];
  const read=File.prototype.arrayBuffer;
  File.prototype.arrayBuffer=async function(...args){
   if(this.name!=='delay.txt')return read.apply(this,args);
   return new Promise((resolve,reject)=>window.releases.push(async()=>{
    try { resolve(await read.apply(this,args)); } catch (err) { reject(err) }
   }));
  };
  Object.defineProperty(navigator,'clipboard',{value:{writeText:async()=>{throw new Error('mock denial')}}});
 });
 await begin();
 for(let i=1;i<=2;i++){
  row.stage='replacement '+i;await fill();await suspended();
  await click('review-second');
  const open=await reviewed('second',origin);
  await resume();await p.waitForFunction(()=>document.getElementById('roll-import-status').hidden);
  const replaced=await pair(valid,''),disabled=await p.isDisabled('#review-second'),concealed=await closed();
  const stale=await reviewed('second',origin);
  row.trials.push({open,replaced,disabled,concealed,stale});
  check('replacement_'+i,open&&replaced&&disabled&&(phase==='baseline'?stale:concealed&&!stale));
 }
 if(phase!=='baseline')await extra();
 row.complete=true;delete row.stage;
 }catch(e){row.error=e.name;row.line=Number(e.stack?.match(/roll.cjs:(\d+)/)?.[1])||0;row.complete=false}finally{await c.close();checkpoint()}
 async function extra(){
  const blocked=()=>p.evaluate(()=>['generate','generate-first','generate-mixed'].every(id=>!document.getElementById(id)||document.getElementById(id).disabled));
  const accepted=()=>p.waitForFunction(()=>document.getElementById('roll-import-status').hidden&&!document.querySelector('.fault'));
  const rejected=()=>p.waitForFunction(()=>!document.getElementById('roll-import-status').hidden&&!!document.querySelector('.fault'));
  const named=name=>p.getByRole('button',{name,exact:true}).click();
  const hide=async()=>{await click('hide');await named('Resume')};
  row.stage='enabled';
  check('replacement_requires_confirmation_or_caution',await p.isDisabled('#generate')&&(!flex||await p.isEnabled('#generate-first')));
  await p.fill('#second',valid);check('generation_after_match',await p.isEnabled('#generate'));
  row.stage='invalid';
  for(const [k,b] of [['invalid',read('invalid-face')],['oversized',read('over-limit')],['empty','']]){
   await click('review-second');await upload(b);await rejected();
   check(k+'_blocked',await pair(valid,valid)&&await blocked()&&await closed());
   await click('keep-roll-entries');
   check(k+'_kept',await pair(valid,valid)&&await p.isEnabled('#generate'));
  }
  row.stage='first replacement';await fill(origin,'');await suspended();await click('review-first');
  check('first_open',await reviewed('first',origin));
  // First disclosure also refreshes confirmation state, superseding the pending file.
  await resume();check('new_first_review_wins',await blocked()&&await pair(origin,'')&&await reviewed('first',origin)&&await p.isVisible('#keep-roll-entries'));
  await upload(valid);await accepted();check('first_reset_on_commit',await closed()&&await pair(valid,''));
  await click('review-first');check('first_current',await reviewed('first',valid));
  await click('review-first');check('first_closed',await closed());
  await click('review-first');await p.fill('#first','123');check('first_edit',await closed()&&await pair('123','')&&await p.isDisabled('#generate'));
  row.stage='copy';await fill();
  await click('review-first');await click('keep-second');check('keep_independent',await pair(origin,origin)&&await closed());
  await click('review-first');await click('discard-second');
  check('deliberate_clear',await pair(origin,'')&&await reviewed('first',origin)&&await p.isDisabled('#review-second'));
  await click('copy-rolls');await click('cancel-roll-copy');check('cancel_copy',await closed());
  await p.fill('#second',origin);
  await suspended();await click('review-second');await click('copy-rolls');await click('confirm-roll-copy');
  await p.waitForSelector('.roll-manual');await resume();await accepted();check('manual_copy_reset',await pair(valid,'')&&await closed()&&!await p.locator('.roll-manual').count());
  row.stage='second replacement';
  await fill();await suspended();await click('review-second');await click('review-second');
  check('second_closed',await closed()&&await blocked());
  await click('review-second');await p.fill('#second','123');await resume();
  check('second_edit_cancels',await pair(origin,'123')&&await closed()&&await p.isDisabled('#generate'));
  await fill();await suspended();await p.fill('#first','345');await resume();
  check('first_edit_cancels',await pair('345','')&&await closed()&&await p.isDisabled('#generate'));
  await fill();await suspended();await upload(origin);await accepted();await resume();
  check('new_file_wins',await pair(origin,'')&&await closed());
  await fill();await suspended();await upload('7');await rejected();await resume();
  check('new_failure_wins',await pair(origin,origin)&&await blocked()&&await closed());await click('keep-roll-entries');
  await suspended();await click('keep-roll-entries');await resume();check('cancel_pending',await pair(origin,origin)&&await p.isEnabled('#generate'));
  row.stage='hide';await click('review-second');await hide();
  check('hide_resume',await pair(origin,origin)&&await closed());await suspended();await click('review-second');await hide();await resume();
  check('hidden_read_canceled',await pair(origin,origin)&&await closed()&&await blocked());await click('keep-roll-entries');
  row.stage='timer';
  // Intercept only exact 30 s review timers. Other clocks continue normally.
  await p.evaluate(()=>{
   const set=window.setTimeout,clear=window.clearTimeout;
   let t=0,last=0;const tasks=new Map();
   window.setTimeout=(fn,ms,...args)=>{if(ms!==30000)return set.call(window,fn,ms,...args);tasks.set(--last,[t+ms,fn]);return last};
   window.clearTimeout=id=>{tasks.delete(id);return clear.call(window,id)};
   window.advanceReview=ms=>{t+=ms;for(const [id,[due,fn]] of tasks)if(due<=t){tasks.delete(id);fn()}};
  });
  const step=ms=>p.evaluate(ms=>window.advanceReview(ms),ms);
  await click('review-second');await step(29900);check('still_open_29_9',await reviewed('second',origin));await step(200);
  check('expired_30_1',await closed());
  await suspended();await click('review-second');await step(15000);await resume();await accepted();
  await click('review-first');await step(15100);
  check('old_timer_canceled',await reviewed('first',valid));await step(15100);check('fresh_timer_expires',await closed());
  if(flex){
   row.stage='method';await fill();await click('review-second');await p.check('#rule-ian');
   check('method_reset',await pair(origin,origin)&&await closed());
   await suspended();await click('review-second');await p.check('#rule-literal');await resume();
   check('method_interrupt',await closed()&&await pair(origin,origin)&&await blocked());await click('keep-roll-entries');
  }
  row.stage='keypad';await fill('1','');await p.focus('#first');await p.locator('.pad button').nth(2).click();check('pad_first',await pair('13',''));
  await named('Undo last character');check('undo_first',await pair('1',''));
  await p.focus('#second');await p.locator('.pad button').nth(1).click();check('pad_second',await pair('1','2'));
  await named('Undo last character');check('undo_second',await pair('1',''));
  row.stage='paste';await p.fill('#first','');
  const paste=async(id,digits)=>p.locator('#'+id).evaluate((el,digits)=>{
   el.focus();const e=new Event('paste',{bubbles:true,cancelable:true});Object.defineProperty(e,'clipboardData',{value:{getData:()=>digits}});el.dispatchEvent(e);
  },digits);
  await paste('first',valid.match(/.{1,5}/g).join('\n'));await paste('second',valid);check('paste_match',await p.isEnabled('#generate'));
  await p.fill('#second','3'.repeat(55));
  if(!flex)await click('generate');
  check('mismatch_stops',!await p.isVisible('#reveal')&&(flex?await blocked():await p.isVisible('.fault')));
  await fill('1'.repeat(55));check('repeated_rolls',await p.isEnabled('#generate'));
  await p.fill('#first','7');check('invalid_edit',await blocked()&&await p.isVisible('.fault'));
  if(!flex){await p.fill('#first','1'.repeat(56));check('excess_blocked',await blocked());}
  row.stage='restart';await fill();await suspended();await click('review-second');await named(flex?'Discard rolls & restart':'Discard entire batch & restart');
  await resume();check('restart_clean',!await p.locator('#dice-review-panel,#first,#second').count());
  row.stage='switch';
  await p.selectOption('#length','256');await p.selectOption('#method',source==='hybrid'?'physical':'hybrid');
  await p.check('#empty');await p.check('#review');await click('begin');await p.waitForSelector('#first');
  check('changed_source_length',await pair('','')&&await closed()&&await blocked());
  row.stage='clear';await fill();await suspended();await click('review-second');await click('clear');await begin();await resume();
  check('clear_cancels_pending',await pair('','')&&await closed()&&await blocked());
  await click('clear');
 }

}
(async()=>{
 const drivers=[['Playwright Chromium',{}],['WebKit',{}]];
 for(const [engine,options] of drivers){
  const b=await (engine==="WebKit"?webkit:chromium).launch({headless:true,...options});
  report.engines.push({engine,version:b.version()});
  try{for(const ed of ['B2','B3','B4'])await Promise.all(['expert','workbench'].map(async form=>{for(const mode of ['physical','hybrid'])await run(b,engine,ed,form,mode)}))}
  finally{await b.close()}
 }
 const rows=report.rows;
 report.total=rows.flatMap(x=>Object.values(x.tests)).length;
 report.pass=rows.flatMap(x=>Object.values(x.tests)).filter(Boolean).length;
 report.stale=rows.flatMap(x=>x.trials).filter(x=>x.stale).length;
 report.trials=rows.flatMap(x=>x.trials).length;
 const failed=rows.filter(x=>!x.complete);checkpoint();
 console.log(phase,report.pass,report.total,report.trials,report.stale,report.exceptions,report.external,report.sockets,failed.map(x=>[x.edition,x.form,x.source,x.stage,x.error]));
 if(report.trials!==48||report.exceptions||report.external||report.sockets||failed.length||rows.length!==24)process.exitCode=1;
})().catch(e=>{checkpoint();console.error(e.name);process.exitCode=1});
