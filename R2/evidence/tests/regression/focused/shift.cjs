'use strict';
const chromium=require('playwright')[process.env.ENGINE||'chromium'];
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const release=process.env.RELEASE;
if(!process.env.APP_ROOT || !['Flexible-Dice'].includes(release)) throw Error('Provide APP_ROOT and RELEASE');
const root=path.resolve(process.env.APP_ROOT);
(async()=>{
 const browser=await chromium.launch({headless:true});
 const report={finding:'PC-07',release,engine:process.env.ENGINE||'chromium',version:browser.version(),external:0,errors:0,sockets:0,rows:[]};
 try {
  for (const edition of ['B2','B3','B4']) for(const page of ['expert','workbench']) {
   const row={edition,page,checks:{}};
   report.rows.push(row);
   const uri=pathToFileURL(path.join(root,edition,'release',page+'.html')).href;
   const ctx=await browser.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,reducedMotion:'reduce',viewport:{width:320,height:760}});
   const ok=(name,x)=>{row.checks[name]=!!x};
   let stage='load';
   try{
    await ctx.route('**/*',r=>{if(r.request().url()===uri)return r.continue();report.external++;return r.abort()});
    await ctx.routeWebSocket('**/*',route=>{report.sockets++;route.close()});
    const p=await ctx.newPage();
    p.setDefaultTimeout(14000);
    p.on('pageerror',()=>report.errors++);
    await p.goto(uri);await p.click('#legacy');
    const op=p.locator('.lg-options select').first(),input=p.locator('.lg-step input'),show=p.locator('.lg-actions button'),caption=p.locator('#legacy-direction');
    await p.fill('.legacy textarea','cat zoo');await op.selectOption('disguise');await input.fill('');
    stage='blank';
    const meta=await input.evaluate(e=>({
     required:e.required,missing:e.validity.valueMissing,valid:e.validity.valid,
     aria:e.getAttribute('aria-invalid'),links:e.getAttribute('aria-describedby')?.split(/\s+/).includes('legacy-direction'),
     label:e.labels?.[0]?.textContent.includes('Signed shift')
    }));
    ok('requiredAndLabeled',meta.required&&meta.label);
    ok('emptyExposesMissing',meta.missing&&!meta.valid&&meta.aria!=='false');
    ok('emptyBlocked',await show.isDisabled());
    ok('descriptionLinked',meta.links&&await caption.isVisible()&&(await caption.innerText()).includes('-10'));
    ok('narrowView',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    stage='disguise';
    await input.fill('-10');
    ok('validNegative',await show.isEnabled()&&await input.getAttribute('aria-invalid')==='false'&&await input.evaluate(e=>e.validity.valid));
    ok('negativeCaption',(await caption.innerText()).includes('by -10 '));
    const ticks=await p.locator('.lg-tape small').allTextContents();
    ok('negativeRuler',ticks.includes('-10')&&ticks.every(t=>/^[+-]?\d+$/.test(t)));
    await show.click();
    ok('resultRevealed',await show.getAttribute('aria-expanded')==='true');
    stage='reject';
    await input.fill('−10');
    ok('unchangedAsciiGrammar',await show.isDisabled()&&await input.getAttribute('aria-invalid')==='true');
    ok('invalidated',await show.getAttribute('aria-expanded')==='false'&&!(await p.locator('#legacy-output').textContent()).trim());
    ok('specificHint',(await caption.innerText()).includes('hyphen')&&(await caption.innerText()).includes('-10'));
    stage='restore';
    await op.selectOption('restore');await input.fill('+10');
    ok('restoreCaption',(await caption.innerText()).includes('by -10 '));
    await input.fill('-10');
    ok('oppositeSign',(await caption.innerText()).includes('by +10 '));
    await input.press('ArrowDown');
    ok('stepPreservesAscii',await input.inputValue()==='-11'&&await show.isEnabled());
    await input.fill('0');
    ok('identity',await show.isEnabled()&&(await caption.innerText()).includes('Identity shift'));
    await input.fill('-1000000000000');
    ok('boundary',await show.isEnabled());
    await input.fill('-1000000000001');
    ok('outOfRange',await show.isDisabled()&&await input.getAttribute('aria-invalid')==='true');
    await input.fill('');
    ok('blankAfterError',await show.isDisabled()&&await input.evaluate(e=>e.validity.valueMissing&&e.getAttribute('aria-invalid')!=='false'));
    await p.click('#clear');row.complete=true;
   }catch(e){row.stage=stage;row.error=e.name}
   finally{await ctx.close()}
  }
 }finally{
  await browser.close();
  const values=report.rows.flatMap(x=>Object.values(x.checks));
  report.passed=values.filter(Boolean).length;
  report.total=values.length;
  report.ok=report.rows.length===6&&report.rows.every(x=>x.complete)&&report.total===114&&report.passed===report.total&&!report.errors&&!report.sockets&&!report.external;
  fs.writeFileSync('pc07-'+release+'.json',JSON.stringify(report,null,2)+'\n');
  console.log(release,report.ok,report.passed,report.total);
  if(!report.ok){console.log(report.rows.map(x=>[x.edition,x.page,x.stage,x.error,Object.keys(x.checks).filter(k=>!x.checks[k])]));process.exitCode=1}
 }
})().catch(e=>{console.error(e.name);process.exitCode=1});
