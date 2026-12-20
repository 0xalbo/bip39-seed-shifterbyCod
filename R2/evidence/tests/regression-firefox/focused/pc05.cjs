'use strict';
const chromium=require('playwright')[process.env.ENGINE||'chromium'];
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const root=process.env.APP_ROOT, release=process.env.RELEASE;
if(!root || !['Flexible-Dice'].includes(release))throw Error('Set APP_ROOT and RELEASE');
(async()=>{
 const b=await chromium.launch({headless:true}), results={release,engine:process.env.ENGINE||'chromium',version:b.version(),external:0,errors:0,rows:[]};
 async function run(edition,page){
  const row={edition,page,tests:{}};results.rows.push(row);
  const c=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false});
  const url=pathToFileURL(path.resolve(root,edition,'release',page+'.html')).href;
  await c.route('**/*',r=>{if(r.request().url()===url)return r.continue();results.external++;return r.abort()});
  await c.routeWebSocket('**/*',r=>{results.external++;r.close()});
  const p=await c.newPage();
  p.on('pageerror',()=>results.errors++);p.setDefaultTimeout(14000);
  const named=name=>p.getByRole('button',{name,exact:true}), click=s=>p.locator(s).click(), visible=s=>p.locator(s).isVisible(), esc=()=>p.keyboard.press('Escape');
  const hidden=async()=>await visible('dialog[aria-label="Screen hidden"][open]')&&await p.locator('main').evaluate(e=>e.hidden&&e.inert);
  const resume=()=>named('Resume').click();
  let stage='launch';
  const check=(name,value)=>{row.tests[name]=!!value; if(!value)throw Error(name)};
  const legacySafe=async()=>await p.locator('#legacy-output').evaluate(e=>!e.childElementCount)&&await p.locator('.lg-actions button').getAttribute('aria-expanded')==='false'&&!(await visible('.legacy textarea'))&&await visible('#show-legacy-draft')&&!(await p.locator('canvas,#qr-modal').count());
  const backupSafe=async()=>!(await p.locator('#phrase,#qr-modal,canvas').count())&&await named('Reveal words').isVisible();
  async function legacyQR(){
   await named('Reveal result').click();
   await p.getByText('Full-secret text QR',{exact:true}).click();
   await click('#legacy-output details button');await named('Reveal full-secret QR').click();
   await p.locator('#qr-modal canvas').waitFor({state:'visible'});
  }
  try {
   await p.goto(url);stage='restore';
   await click('#restore');check('demoReady',await p.locator('#words').evaluate(e=>!!e.value));
   await click('#hide');check('hideDemo',await hidden());await resume();
   check('restoreHidden',!(await visible('#words'))&&await visible('#show-draft'));
   await click('#show-draft');check('restoreEditable',await p.locator('#words').evaluate(e=>!!e.value&&e===document.activeElement));
   const probe='sample-entry-for-interface-only';
   await p.fill('#words',probe);
   await esc();await resume();await esc();await resume();
   check('repeatedHide',await p.locator('#show-draft').count()===1&&!await visible('#words'));
   await click('#show-draft');check('editPreserved',await p.inputValue('#words')===probe);
   await p.selectOption('#inputMode','hex');await p.fill('#words','0011');await click('#hide');await resume();
   check('hexHidden',!(await visible('#words'))&&await visible('#show-draft'));
   await click('#show-draft');check('hexPreserved',await p.inputValue('#words')==='0011');
   await click('#clear');check('draftRemoved',await p.locator('#show-draft').count()===0);
   stage='legacy';await click('#legacy');await legacyQR();
   await esc();await p.locator('#qr-modal').waitFor({state:'detached'});
   check('escapeRemasksLegacy',await legacySafe());
   await esc();check('secondEscapeHides',await hidden());await resume();
   check('legacyResumeConcealed',await legacySafe());
   await click('#show-legacy-draft');check('legacyInputAvailable',await visible('.legacy textarea')&&await named('Reveal result').isVisible());
   await legacyQR();await p.locator('#qr-modal').getByText('Close',{exact:true}).click();
   check('closeRemasksLegacy',await legacySafe());await click('#show-legacy-draft');
   await legacyQR();await p.locator('#qr-modal').getByText('Hide now',{exact:true}).click();await resume();
   check('qrHideRemasksLegacy',await legacySafe());await click('#show-legacy-draft');
   await named('Reveal result').click();await click('#hide');await resume();
   check('ordinaryHideRemasksLegacy',await legacySafe());await click('#show-legacy-draft');
   await named('Reveal result').click();check('legacyReversible',await p.locator('#legacy-output .lg-grid li strong').first().isVisible());
   await click('#clear');stage='private';
   await click('#session');await click('#agree');await click('#enter');await click('#restore');
   await p.fill('#words',probe);if(await p.inputValue('#words')!==probe)throw Error('fixture not delivered');await click('#hide');await resume();
   check('privateRestoreHidden',!(await visible('#words'))&&await visible('#show-draft'));
   await click('#show-draft');check('privateEditPreserved',await p.inputValue('#words')===probe);
   await click('#hide');await p.locator('dialog[open]').getByText('Clear session',{exact:true}).click();await click('#restore');
   check('clearWhileMasked',!(await p.inputValue('#words'))&&await visible('#words')&&!await visible('#show-draft'));
   await click('#clear');stage='generated';
   await click('#create');if(await visible('#agree')){await p.check('#agree');await click('#enter')}
   await p.selectOption('#network','testnet');await p.check('#empty');await p.selectOption('#length','128');await p.selectOption('#method','physical');
   await p.check('#review');await click('#begin');
   for(const field of ['#first','#second'])await p.fill(field,'1234564326513'.repeat(5).slice(0,55));
   await click('#generate');await click('#reveal');
   check('backupReveals',await visible('#phrase'));
   await p.getByText('Expert view · full secret',{exact:true}).click();await click('#hide');await resume();
   check('backupRemasked',await backupSafe());
   await click('#reveal');check('backupRestoredOnRequest',await visible('#phrase'));
   await p.getByText('Full-secret QR',{exact:true}).click();await named('Open full-secret QR').click();await named('Reveal full-secret QR').click();await esc();
   check('backupQREscapeConceals',await backupSafe());
   await click('#reveal');await click('#reveal');check('manualConceal',await backupSafe());
   await click('#clear');row.complete=true;
  }catch(e){row.failure={stage,type:e.name,line:Number(e.stack?.match(/pc05.cjs:(\d+)/)?.[1])||0}}
  finally{await c.close()}
 }
 try{for(const ed of ['B2','B3','B4'])for(const page of ['expert','workbench'])await run(ed,page)}
 finally{await b.close()}
 results.passed=results.rows.reduce((sum,x)=>sum+Object.values(x.tests).filter(Boolean).length,0);
 const incomplete=results.rows.filter(x=>!x.complete).map(x=>[x.edition,x.page,x.failure,Object.keys(x.tests).filter(k=>!x.tests[k])]);
 fs.writeFileSync('pc05-'+release+'.json',JSON.stringify(results,null,2)+'\n');
 console.log(release,results.passed,incomplete,results.external,results.errors);
 if(incomplete.length||results.external||results.errors)process.exitCode=1;
})().catch(e=>{console.error(e.name);process.exitCode=1});
