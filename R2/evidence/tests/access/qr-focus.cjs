const {root,pages,run,visit,settle,revision,lineno}=require('./shared.cjs');
run(async({setup,result})=>{
 const p=await setup();
 const exercise=async(kind,trigger,dismissChoice,after)=>{
  const modal=p.locator('#qr-modal[open]');
  await trigger.press('Enter');await modal.waitFor();
  const inside=()=>modal.evaluate(e=>e.contains(document.activeElement));
  const opened=await inside();
  await modal.locator('button.primary').press('Enter');
  await modal.locator('canvas').waitFor();await settle(p);
  const afterReveal=await inside();
  if(dismissChoice==='Escape')await p.keyboard.press('Escape');
  else await modal.getByRole('button',{name:'Close',exact:true}).press('Enter');
  await modal.waitFor({state:'detached'});await settle(p);
  const restored=await p.evaluate(q=>!!document.activeElement.matches(q),after);
  const concealed=await p.locator('#qr-modal, #phrase, #shareWords, #legacy-output .lg-grid').count()===0;
  return {kind,dismissChoice,opened,afterReveal,restored,concealed,pass:opened&&afterReveal&&restored&&concealed};
 };
 for(const s of pages.filter(x=>/(expert|workbench)\.html$/.test(x))){
  const row={s,scenarios:[]};result.rows.push(row);
  let phase='start';
  try{
   await visit(p,root+s);
   for(const how of ['Escape','Close']){
    phase='legacy-'+how;
    if(how==='Escape')await p.click('#legacy');else await p.click('#show-legacy-draft');
    await p.getByRole('button',{name:'Reveal result',exact:true}).press('Enter');await p.locator('#legacy-output details summary').press('Enter');
    row.scenarios.push(await exercise('legacy',p.locator('#legacy-output details button'),how,'#show-legacy-draft'));
   }
   phase='split';await p.click('#clear');await p.click('#split');await p.check('#trust');await p.click('#make');
   for(const how of ['Escape','Close']){
    if(!await p.locator('#shareWords').isVisible())await p.click('#showShare');
    row.scenarios.push(await exercise('split',p.locator('#shareQR'),how,'#shareQR,#showShare'));
   }
   phase='backup';await p.click('#clear');await p.click('#create');if(await p.locator('#agree').isVisible()){await p.check('#agree');await p.click('#enter')}
   await p.selectOption('#network','testnet');await p.check('#empty');await p.selectOption('#length','128');await p.selectOption('#method','physical');
   await p.check('#review');await p.click('#begin');for(const f of ['#first','#second'])await p.fill(f,'1234564326513'.repeat(5).slice(0,55));await p.click('#generate');
   for(const how of ['Escape','Close']){
    await p.click('#reveal');await p.getByText('Full-secret QR',{exact:true}).press('Enter');
    row.scenarios.push(await exercise('backup',p.getByRole('button',{name:'Open full-secret QR'}),how,'#reveal'));
   }
   await p.click('#clear');
  }catch(e){result.interrupted.push({s,phase,type:e.name,line:e.stack?.match(/qr-focus.cjs:(\d+)/)?.[1]||lineno(e)})}
 }
 await p.context().close();
});
