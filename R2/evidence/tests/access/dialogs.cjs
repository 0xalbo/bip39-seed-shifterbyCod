const {root,pages,run,visit,settle,ax,inspect,status,stop,lineno}=require('./shared.cjs');
run(async({setup,result})=>{
 const p=await setup({},[root],true), l=s=>p.locator(s), click=s=>l(s).click(), button=name=>p.getByRole('button',{name,exact:true}), wait=s=>l(s).first().waitFor(), key=k=>p.keyboard.press(k);
 for(const s of pages.filter(x=>/(expert|workbench|watch-only)\.html$/.test(x))){
  const row={s,states:[],checks:{}};result.rows.push(row);let phase='start';
  async function sample(name,modal=false){
   phase=name;
   const obs={name,modal,measurements:[],ax:await ax(p)};
   for(const [width,height] of [[320,640],[768,900],[1280,900]]){
    await p.setViewportSize({width,height});await settle(p);
    const m=await inspect(p);obs.measurements.push(status(m)?{width,controls:m.controls,ok:true}:{...m,ok:false});
   }
   if(modal){
    obs.openFocus=await p.evaluate(()=>!!document.activeElement.closest('dialog[open]'));
    obs.focusStops=0;obs.escapes=0;obs.unmarked=0;
    const share=name.startsWith('share QR');
    if(share)await p.evaluate(()=>{window.__sampleLostFocus=0;window.addEventListener('blur',()=>window.__sampleLostFocus++,{once:true})});
    for(const k of ['Tab','Tab','Tab','Shift+Tab','Shift+Tab','Tab']){
     await key(k);
     if(share&&!(await l('dialog[open]').count())){
      obs.closedOnBlur=await p.evaluate(()=>window.__sampleLostFocus>=1&&!document.getElementById('shareWords'));
      if(!obs.closedOnBlur)obs.escapes++;
      break
     }
     const item=await stop(p);
     if(item){obs.focusStops++;if(item.outside||item.hidden)obs.escapes++;if(!item.outline)obs.unmarked++}
    }
   }
   row.states.push(obs)
  }
  try{
   await visit(p,root+s+'?theme=contrast');
   await click('#hide');await sample('hidden',true);await button('Resume').press('Enter');row.checks.resumed=!(await l('dialog[open]').count());
   if(s.includes('watch-only')){
    await button('Load public BIP84 example').click();await click('#derive');await wait('.address');
    await sample('watch rows');await l('.address details summary').first().click();await sample('watch details');
    await button('Address QR').first().press('Enter');await sample('address QR',true);await key('Escape');
    row.checks.publicClose=!(await l('dialog[open]').count());await click('#clear');continue
   }
   await click('#restore');await sample('restore');await button('Read QR code').press('Enter');await sample('local image',true);await key('Escape');
   row.checks.scannerFocus=await button('Read QR code').evaluate(e=>e===document.activeElement);
   await click('#derive');await wait('.fault');await sample('invalid passphrase choice');
   row.checks.validationRole=await l('.fault').first().evaluate(e=>!!e.closest('[role=alert],[role=status],[aria-live]')||document.activeElement===e);
   await l('#empty').check();await click('#derive');await wait('.address');
   const refs=await l('.address strong').allTextContents();await l('#reference').fill(refs[1]);await l('#reference2').fill(refs[0]);await click('#derive');
   await wait('[data-reference-state="mismatch"]');await sample('mismatch');await click('#clear');
   await click('#explore');await sample('explore');await click('#clear');
   await click('#legacy');await l('.legacy select').first().selectOption('disguise');await button('Reveal result').press('Enter');await button('Copy disguised words').press('Enter');await sample('copy warning');await button('Cancel').press('Enter');
   row.checks.copyCanceled=!await l('#legacy-copy-warning').isVisible();await click('#clear');
   await click('#legacy');await button('Reveal result').press('Enter');await l('#legacy-output details summary').press('Enter');await l('#legacy-output details button').press('Enter');
   await sample('full QR consent',true);await button('Reveal full-secret QR').press('Enter');await sample('full QR preview',true);await key('Escape');await click('#clear');
   await click('#split');await sample('split');await l('#trust').check();await click('#make');await wait('#showShare');await click('#showShare');await sample('share');
   await click('#shareQR');await sample('share QR warning',true);
   // Browser chrome can receive focus at a dialog boundary. Share QR intentionally
   // closes on window blur. Reopen it explicitly before testing disclosure.
   if(!(await l('dialog[open]').count()))await l('#shareQR').press('Enter');
   await button('Reveal one share QR').press('Enter');await sample('share QR preview',true);if(await l('dialog[open]').count())await key('Escape');await click('#clear');
   await click('#split');await click('#drill');await sample('reconstruction');await click('#clear');
   await click('#create');await sample('private consent');await l('#agree').check();await click('#enter');await sample('create');
   await l('#empty').check();await l('#method').selectOption('physical');await l('#length').selectOption('128');await l('#review').check();await click('#begin');
   await l('#first').fill('1234213');await click('#review-first');await sample('roll review');
   row.checks.noDigitsInLive=await p.evaluate(()=>![...document.querySelectorAll('[aria-live],[role=alert],[role=status]')].some(n=>n.innerText.replace(/\s/g,'').includes('1234213')));
   await click('#hide');await sample('hidden rolls',true);await button('Resume').press('Enter');await sample('resumed rolls');
   row.checks.reviewDismissed=!(await l('#copy-rolls').isVisible());
   await click('#clear');
  }catch(e){result.interrupted.push({s,phase,type:e.name,line:lineno(e)})}
 }
 await p.context().close();
});
