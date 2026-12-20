'use strict';
const {session}=require('./session');
const fs=require('node:fs');
const marker='DisposableNoWallet937';
const probe=async(p)=>p.evaluate(m=>!document.body.textContent.includes(m)&&![...document.querySelectorAll('input,textarea')].some(e=>e.value.includes(m))&&!location.href.includes(m),marker);
async function pageCheck(visit,file){
 const s=await visit(file);
 const {page:p,button,click,events}=s;
 const result={page:file.replace('/release/',' ').replace('/',' ').replace('.html',''),events};
 const field=selector=>p.locator(selector);
 const visible=selector=>field(selector).isVisible();
 const blank=selector=>field(selector).evaluate(e=>!e.value.length);
 const label=selector=>field(selector).innerText();
 const screenHidden=async()=>await visible('dialog[aria-label="Screen hidden"][open]')&&await field('main').evaluate(e=>e.hidden&&e.inert);
 const plain=selector=>field(selector).evaluate(e=>e.type==="text"||e.type==="textarea");
 const masked=selector=>field(selector).evaluate(e=>e.type==="password");
 const privateMode=async()=>/Return to demo/i.test(await label('#session'));
 const storage=async()=>{
  const t=await s.storage();
  result.storageSamples=(result.storageSamples||0)+1;
  for(const [k,v] of Object.entries(t)){
    if(v==="unavailable"){result.storageUnavailable??={};result.storageUnavailable[k]=true}
    else if(v){result.nonemptyStorage??={};result.nonemptyStorage[k]=true}
  }
 };
 const fill=sel=>field(sel).fill(marker);
 let stage="load";
 try{
   await storage();
   result.hasHeading=!!(await p.locator('h1').count());
   if(file.endsWith('watch-only.html')){
    stage='watch';
    result.noSeedFields=(await field('#words,#pass,#seedMode').count())===0;
    await fill('#xpub');await storage();
    await p.keyboard.press('Escape');
    result.escapeHides=await screenHidden();
    await button('Resume').click();
    result.resumesXpub=!(await probe(p));
    await click('#clear');
    result.clear=await probe(p)&&await blank('#xpub');
    await storage();
   }else if(/\/(expert|workbench)\.html$/.test(file)){
    stage='demo';
    result.demoDefault=!await privateMode()&&/public demo/i.test(await label('.mode'));
    await click('#restore');
    result.demoPopulatesWords=!await blank('#words');
    result.demoRestoreEditable=await field('#words').isEditable();
    result.demoRestoreWarning=/disposable backup|never enter a live/i.test(await label('main'));
    await fill('#words');
    await click('#session');
    result.demoRemovedOnGate=await probe(p);
    await click('#enter');
    result.agreementRequired=await visible('#agree')&&!await privateMode();
    await click('#agree');await click('#enter');await click('#restore');
    result.privateStartsBlank=await privateMode()&&await blank('#words')&&await blank('#pass');
    result.restoreWordsVisible=await plain('#words');
    result.restorePasswordMasked=await masked('#pass');
    result.restoreAutocompleteOff=await field('#words,#pass').evaluateAll(es=>es.every(e=>e.autocomplete==='off'&&!e.spellcheck));
    await fill('#words');await fill('#pass');await storage();
    stage='read QR';
    await button('Read QR code').click();
    result.qrInputWarning=/cameras and photo libraries may keep copies/i.test(await label('#qr-modal'));
    result.noCameraAutoStart=events.hardwareRequests===0;
    await p.keyboard.press('Escape');await field('#qr-modal').waitFor({state:'hidden'});
    result.escapeClosedReader=await visible('#words')&&!await screenHidden();
    await p.keyboard.press('Escape');
    result.escapeHides=await screenHidden();
    result.resumeWarning=/anyone can resume without a password/i.test(await label('dialog[open]'));
    await button('Resume').click();
    result.resumeRestoreIsPlain=await plain('#words')&&await visible('#words')&&!await blank('#words');
    await click('#hide');
    result.hideControl=await screenHidden();
    await field('dialog[open]').getByText('Clear session',{exact:true}).click();
    result.clearHidden=await probe(p)&&await visible('#restore');
    await click('#restore');
    result.restoreBlankAfterClear=await blank('#words')&&await blank('#pass');
    await field('#words').press('Control+z');
    result.undoAfterClearBlank=await blank('#words')&&await probe(p);
    await fill('#words');await click('#session');
    result.returnDemoClears=await probe(p)&&!await privateMode();
    await click('#restore');result.demoRepopulatesAfterReturn=!await blank('#words')&&await probe(p);
    await click('#clear');
    stage='explore';
    await click('#explore');await click('#seedMode');
    result.seedExploreNeedsGate=await visible('#agree');
    await click('#agree');await click('#enter');
    result.seedExploreBlank=await blank('#words')&&await blank('#pass');
    result.seedExploreMasked=await masked('#words')&&await masked('#pass');
    result.exploreClipboardWarning=/clipboard history and password managers/i.test(await label('main'));
    await fill('#words');await fill('#pass');
    await button('Show words').click();
    result.exploreReveals=await plain('#words');
    await button('Mask words').click();
    result.exploreRemasks=await masked('#words');
    await button('Show words').click();
    result.passToggle=await visible('#showPass');
    if(result.passToggle){await click('#showPass');result.passReveal=await plain('#pass')}
    await p.keyboard.press('Escape');
    result.exploreHidden=await screenHidden();
    await button('Resume').click();
    result.resumeExploreRemasks=await masked('#words')&&await masked('#pass')&&!await blank('#words')&&!await blank('#pass');
    await click('#clear');
    result.clearActive=await probe(p)&&await visible('#restore');
    stage='history';
    const start=require('node:url').pathToFileURL(require('node:path').join(process.env.APP_ROOT,file)).href;
    await p.goto(start);await p.reload();
    await click('#restore');await fill('#words');await fill('#pass');
    const beforeBack=p.url();await p.goBack({waitUntil:'domcontentloaded',timeout:2200});
    result.backHomeFromRestore=beforeBack!==p.url()&&await visible('#restore')&&await probe(p);
    await p.goForward({waitUntil:'domcontentloaded',timeout:2200});
    result.forwardResetsRestore=p.url()===beforeBack&&await probe(p)&&await visible('#words');
    await fill('#words');await fill('#pass');await p.reload();
    result.reloadDropsInput=await probe(p);
    await click('#clear');
    stage='legacy QR';
    await click('#legacy');
    result.legacyHidden=(await field('#legacy-output').evaluate(e=>!e.childElementCount));
    await button('Reveal result').click();
    result.legacyDisplayed=await field('#legacy-output .lg-grid li strong').first().isVisible();
    await button('Hide result').click();
    result.legacyConceals=await field('#legacy-output').evaluate(e=>!e.childElementCount);
    await button('Reveal result').click();
    await p.getByText('Full-secret text QR',{exact:true}).click();
    result.qrDisclosure=/screenshots, photos and printers/i.test(await label('#legacy-output details'));
    await field('#legacy-output details button').click();
    result.qrWarning=/full secret.*scan reveals/i.test(await label('#qr-modal'));
    result.qrNoPreviewBeforeReveal=await field('#qr-modal canvas').count()===0;
    await button('Reveal full-secret QR').click();
    result.qrOnlyAfterReveal=await visible('#qr-modal canvas');
    await p.keyboard.press('Escape');await field('#qr-modal').waitFor({state:'hidden'});
    result.escapeRemovesQR=await field('canvas').count()===0;
    result.escapeLeavesLegacyWords=await field('#legacy-output .lg-grid li strong').first().isVisible()&&await button('Hide result').isVisible();
    await p.keyboard.press('Escape');
    result.secondEscapeHides=await screenHidden();
    await button('Resume').click();
    result.resumeLegacyWordsVisible=await field('#legacy-output .lg-grid li strong').first().isVisible()&&await button('Hide result').isVisible();
    await click('#show-legacy-draft');
    await button('Reveal result').click();
    await p.getByText('Full-secret text QR',{exact:true}).click();
    await field('#legacy-output details button').click();await button('Reveal full-secret QR').click();
    await field('#qr-modal').getByText('Hide now',{exact:true}).click();
    result.qrHideRemovesCanvas=await screenHidden()&&await field('canvas').count()===0;
    await button('Resume').click();
    result.noQRonResume=!await visible('#qr-modal')&&await field('canvas').count()===0;
    stage='clipboard';await click('#show-legacy-draft');
    await field('.legacy select').first().selectOption('disguise');
    await button('Reveal result').click();
    await button('Copy disguised words').click();
    result.copyWarning=/clipboard history, sync.*clearing this session cannot remove/i.test(await label('#legacy-copy-warning'));
    result.noAutoCopy=events.clipboardWrites===0;
    await button('Cancel').click();
    result.copyCancel=events.clipboardWrites===0&&!await visible('#legacy-copy-warning');
    await button('Copy disguised words').click();await button('Confirm copy').click();
    await field('#legacy-manual-copy').waitFor({state:'visible'});
    result.deniedCopyFallback=events.clipboardWrites===1&&await field('#legacy-manual-copy').evaluate(e=>e.readOnly&&e.value.length>0);
    await click('#hide');await button('Resume').click();
    result.manualCopyAreaOnResume=await visible('#legacy-manual-copy');
    await click('#clear');
    result.clearRemovesLegacyAndCopy=await field('#legacy-output,#legacy-manual-copy,#qr-modal,canvas').count()===0;
    await storage();
    stage='clock';
    await p.clock.install();await p.reload();
    await click('#restore');await fill('#words');await p.clock.fastForward(601000);
    result.hideAt10m=await screenHidden();
    await p.clock.fastForward(300000);
    result.clearAt15m=await probe(p)&&await visible('#restore')&&!await screenHidden();
    await storage();
   }
 }catch(error){
   result.incomplete=stage;result.error=error.name;result.line=Number(error.stack.match(/check\.js:(\d+):/)?.[1]||0);
 }finally{await s.close()}
 return result;
}
(async()=>{
 const {browser,stat,visit}=await session();
 try{
  const out={engine:process.env.ENGINE||'chromium',version:browser.version(),files:stat.length,static:{},runs:[]};
  for(const prop of Object.keys(stat[0]).slice(1))out.static[prop]=stat.filter(row=>row[prop]).length;
  const files=stat.map(x=>x.file);
  await Promise.all(Array.from({length:1},async()=>{while(files.length){const test=await pageCheck(visit,files.shift());out.runs.push(test)}}));
  out.runs.sort((a,b)=>a.page.localeCompare(b.page));
  fs.writeFileSync(process.argv[2],JSON.stringify(out,null,2)+'\n');
  console.log(out.engine,out.version,out.static);
  for(const row of out.runs.filter(r=>r.incomplete||r.page.match(/workbench|expert|watch-only/))){
    console.log(row.page,row.incomplete||'done',row.line||'-',Object.keys(row).filter(k=>row[k]===false),row.nonemptyStorage||'',row.storageUnavailable||'');
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.name);process.exitCode=1});
