'use strict';
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const chromium=require('playwright')[process.env.ENGINE||'chromium'];
const {APP_ROOT,RELEASE}=process.env;
if(!APP_ROOT||!['Flexible-Dice'].includes(RELEASE))throw Error('Set APP_ROOT and RELEASE');
const report={release:RELEASE,engine:process.env.ENGINE||'chromium',platform:process.platform,rows:[],external:0,exceptions:0};
const initial='1234564326513'.repeat(5).slice(0,55), replacement='6123452413456'.repeat(5).slice(0,55);
const bom='\ufeff';
async function run(browser,edition,page,mode){
 const flex=RELEASE==='Flexible-Dice'&&edition==='B4'&&page==='expert'&&mode==='physical';
 const max=flex?1048576:2048;
 const uri=pathToFileURL(path.resolve(APP_ROOT,edition,'release',page+'.html')).href;
 const c=await browser.newContext({offline:true,acceptDownloads:false,permissions:[],serviceWorkers:'block',viewport:{width:320,height:740}});
 const row={edition,page,mode,tests:{}};
 report.rows.push(row);
 await c.route('**/*',r=>{if(r.request().url()===uri)return r.continue();report.external++;return r.abort()});
 const p=await c.newPage();p.setDefaultTimeout(14000);p.on('pageerror',()=>report.exceptions++);
 const expect=(name,value)=>{row.tests[name]=!!value;if(!value)throw Error('check')};
 let at='open';
 const pair=(a,b)=>p.evaluate(([a,b])=>document.getElementById('first').value===a&&document.getElementById('second').value===b&&document.getElementById('file').value==='', [a,b]);
 const blocked=()=>p.evaluate(()=>['generate','generate-first','generate-mixed'].every(id=>!document.getElementById(id)||document.getElementById(id).disabled));
 const upload=(buf,name='test.txt')=>p.setInputFiles('#file',{name,mimeType:'text/plain',buffer:Buffer.from(buf)});
 const accepted=()=>p.waitForFunction(()=>document.getElementById('roll-import-status').hidden&&!document.querySelector('.fault'));
 const rejected=()=>p.waitForFunction(()=>!document.getElementById('roll-import-status').hidden&&!!document.querySelector('.fault'));
 const keep=()=>p.click('#keep-roll-entries');
 const valid=async()=>{await p.fill('#first',initial);await p.fill('#second',initial)};
 const start=async()=>{
  await p.click('#create');
  if(await p.isVisible('#agree')){await p.check('#agree');await p.click('#enter')}
  await p.selectOption('#length','128');await p.selectOption('#method',mode);
  await p.check('#empty');await p.check('#review');await p.click('#begin');await p.waitForSelector('#first')
 };
 const defer=async()=>{await upload(replacement,'delay.txt');await p.waitForFunction(()=>typeof window.releaseRead==='function')};
 const resume=()=>p.evaluate(async()=>{window.releaseRead();delete window.releaseRead;await window.readEnded;await new Promise(r=>setTimeout(r,20))});
 try{
 await p.goto(uri);
 await p.evaluate(()=>{
  const read=File.prototype.arrayBuffer;
  File.prototype.arrayBuffer=async function(...args){
   if(this.name==='fail.txt')throw new TypeError('Synthetic read failure');
   if(this.name!=='delay.txt')return read.apply(this,args);
   await new Promise(resolve=>window.releaseRead=resolve);
   window.readEnded=read.apply(this,args);return window.readEnded;
  };
 });
 await start();await valid();
 expect('two_entries_ready',await p.isEnabled('#generate'));
 for(const [kind,input,name] of [
  ['bad_digit','7'],['empty',''],['wrong_type',replacement,'invalid.csv'],['over_limit','1'.repeat(max+1)],['whitespace',' \r\n\t'],['double_bom',bom+bom+replacement],['embedded_bom',replacement.slice(0,10)+bom+replacement.slice(10)],['malformed_utf8',[255,255]],['read_failure',replacement,'fail.txt'],...(!flex?[['short_record',replacement.slice(1)]]:[])
 ]){
  at=kind;
  await upload(input,name);await rejected();
  expect(kind+'_unchanged_blocked',await pair(initial,initial)&&await blocked()&&await p.isVisible('#keep-roll-entries'));
  await keep();expect(kind+'_reuse',await pair(initial,initial)&&await p.isEnabled('#generate')&&!await p.isVisible('.fault'));
 }
 at='accept';
 for(const [kind,text] of [['bom',bom+replacement],['whitespace',replacement.match(/.{1,5}/g).join(' \r\n\t')],['exact_max',bom+replacement+' '.repeat(max-3-replacement.length)]]){
  await upload(text,'Example.TXT');await accepted();
  expect(kind+'_accepted',await pair(replacement,'')&&await p.isDisabled('#generate')&&(!flex||await p.isEnabled('#generate-first')));
  await valid();
 }
 at='retry';await upload('7');await rejected();await upload(replacement);await accepted();
 expect('valid_after_failure',await pair(replacement,''));
 await valid();await upload('7');await rejected();
 await p.fill('#second',initial.slice(1));await p.fill('#second',initial);
 expect('edit_rechecks',await pair(initial,initial)&&await p.isEnabled('#generate')&&!await p.isVisible('#keep-roll-entries'));
 at='delayed_read';await defer();expect('delayed_blocks',await pair(initial,initial)&&await blocked());await keep();await resume();
 expect('manual_cancel',await pair(initial,initial)&&await p.isEnabled('#generate'));
 await defer();await p.fill('#first','123');await resume();
 expect('new_edit_wins',await pair('123','')&&!await p.isVisible('#keep-roll-entries'));
 await valid();await defer();await upload('7');await rejected();await resume();
 expect('later_rejected_read_wins',await pair(initial,initial)&&await blocked()&&await p.isVisible('#keep-roll-entries'));
 expect('fits_320',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await keep();
 at='session_reset';await defer();await p.click('#clear');await start();await resume();
 expect('clear_invalidates_read',await pair('','')&&await blocked()&&!await p.isVisible('#keep-roll-entries'));
 await p.click('#clear');
 row.complete=true;
 }catch(e){row.stage=at;row.error=e.name;row.complete=false}finally{await c.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true});
 report.version=browser.version();
 try{
 for(const edition of ['B2','B3','B4'])await Promise.all(['expert','workbench'].map(async page=>{for(const mode of ['physical','hybrid'])await run(browser,edition,page,mode)}));
 }finally{
  await browser.close();
  report.passed=report.rows.flatMap(r=>Object.values(r.tests)).filter(Boolean).length;
  const incomplete=report.rows.filter(r=>!r.complete).map(r=>[r.edition,r.page,r.mode,r.stage,r.error]);
  fs.writeFileSync('imports-'+RELEASE+'.json',JSON.stringify(report,null,2)+'\n');
  console.log(RELEASE,report.passed,incomplete,report.external,report.exceptions);
  if(report.external||report.exceptions||incomplete.length||report.rows.length!==12)process.exitCode=1;
 }
})().catch(e=>{console.error(e.name);process.exitCode=1});
