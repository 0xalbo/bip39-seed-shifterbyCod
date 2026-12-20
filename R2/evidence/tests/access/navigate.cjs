const {root,pages,areas,run,visit,settle,revision,lineno}=require('./shared.cjs');
const {pathToFileURL,fileURLToPath}=require('node:url'),fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const base=path.dirname(fileURLToPath(root)), singles=areas.map(e=>pathToFileURL(path.join(base,e)).href+'/');
const digest=buffer=>crypto.createHash('sha256').update(buffer).digest('hex');
run(async({setup,result})=>{
 const p=await setup({acceptDownloads:true},[root,...singles],true);
 // A WebKit history traversal may initially expose the old frame. Require
 // the expected local document and a live body before measuring layout.
 async function ready(start){
  await p.waitForURL(u=>u.href.startsWith(start));
  await p.locator('body').waitFor();
  try{await settle(p)}catch(e){
   if(!/execution context was destroyed|because of a navigation|frame was detached/i.test(e.message))throw e;
   result.navigationRetries=(result.navigationRetries||0)+1;
   await p.waitForURL(u=>u.href.startsWith(start));await p.locator('body').waitFor();await settle(p)
  }
 }
 const row={s:'index.html',checks:{}};result.rows.push(row);
 let phase='launch';
 try{
  await visit(p,root+'index.html?theme=classic');
  row.checks.version=(await p.title()).includes(revision);
  row.checks.anchors=await p.evaluate(()=>[...document.querySelectorAll('a[href^="#"]')].every(a=>!!document.querySelector(a.hash)));
  phase='edition facts';
  for(const ed of areas){
    const b=p.locator('.more[aria-controls="facts'+ed.slice(1)+'"]');await b.press('Enter');
    const open=await b.getAttribute('aria-expanded')==='true';await p.keyboard.press('Escape');
    row.checks['details'+ed]=open&&await b.getAttribute('aria-expanded')==='false'
  }
  phase='word panel';
  await p.locator('#openWords').press('Enter');await p.locator('#numbering').waitFor();
  for(const n of [1,0]){
   await p.selectOption('#numbering',String(n));
   row.checks['numbering'+n]=await p.locator('#english-words li span').evaluateAll((a,n)=>a.length===2048&&a.every((node,i)=>Number(node.textContent)===i+n),n);
  }
  await p.selectOption('#initial',{label:'Z'});row.checks.jump=await p.locator('#english-words').evaluate(e=>e.scrollTop>0);
  await p.locator('#compare-editions > summary').press('Enter');row.checks.compare=await p.locator('#compare-editions').evaluate(e=>e.open);
  phase='docs';
  row.checks.localDocs=await p.locator('a[href*=".txt"],a[href*="SHA256SUMS"]').evaluateAll(a=>a.map(x=>x.href)).then(a=>a.length>=10&&a.every(u=>u.startsWith(root)&&fs.existsSync(fileURLToPath(u))));
  phase='archives';
  const archives=p.locator('a[download][href$=".zip"]');row.archives=[];
  for(let i=0;i<await archives.count();i++){
   const a=archives.nth(i),href=await a.getAttribute('href');if(!/^(B2\/Classic|B3\/Lite|B4\/Pro)\.zip$/.test(href))throw Error('bad filename');
   await a.evaluate(el=>{for(let e=el.parentElement;e;e=e.parentElement)if(e.tagName==='DETAILS')e.open=true;});
   if(!await a.isVisible())continue;
   const [d]=await Promise.all([p.waitForEvent('download'),a.click()]);
   try{
     row.archives.push({file:href,name:d.suggestedFilename()===path.basename(href),match:digest(fs.readFileSync(await d.path()))===digest(fs.readFileSync(fileURLToPath(root+href)))});
   }finally{await d.delete()}
  }
 }catch(e){result.interrupted.push({s:'index.html',phase,type:e.name,line:lineno(e),navigationInterrupted:/execution context was destroyed|because of a navigation|frame was detached/i.test(e.message)})}
 for(const [i,ed] of areas.entries())for(const [mode,link] of [['combined',root+ed+'/'],['standalone',singles[i]]]){
  const r={s:ed,mode,targets:[]};result.rows.push(r);
  phase='hub';
  try{
   if(mode==='combined'){
    await visit(p,root+'index.html');
    await p.selectOption('#theme','classic');await p.locator('.main-link[data-folder="'+ed+'"]').click();
    await p.waitForURL(u=>u.pathname.endsWith('/'+ed+'/index.html'));
   }else await visit(p,link+'index.html?theme=classic');
   r.version=(await p.title()).includes(revision);
   r.theme=await p.evaluate(()=>document.documentElement.dataset.theme==='classic');
   const links=await p.locator('a[href^="release/"]').evaluateAll(a=>a.map(x=>x.getAttribute('href')));
   for(const href of links){
    phase=href.split('?')[0];
    const a=p.locator('a[href="'+href+'"]');await a.focus();const focused=await a.evaluate(e=>document.activeElement===e);await a.press('Enter');
    const dest=link+href;
    await p.waitForURL(u=>u.href===dest);await ready(link+phase);
    const title=await p.title(),target={page:phase,wordList:href.endsWith('#word-list'),focus:focused,title:title.includes(revision),theme:await p.evaluate(()=>document.documentElement.dataset.theme==='classic')};
    if(phase==='release/watch-only.html'){
     await p.getByRole('button',{name:'Load public BIP84 example'}).click();await p.locator('#derive').click();await p.locator('.address').first().waitFor();
     target.publicWatch=await p.locator('.address').count()===5;
     await p.locator('#clear').click();target.clear=await p.locator('.address').count()===0
    }
    await p.reload();await ready(link+phase);target.reload=(await p.title())===title;
    const edition=link+'index.html';await p.goBack();await ready(edition);
    target.back=p.url().startsWith(edition);
    await p.goForward();await ready(link+phase);target.forward=p.url().startsWith(link+phase);
    await p.goBack();await ready(edition);target.returned=p.url().startsWith(edition);r.targets.push(target);
    if(!target.returned)await visit(p,edition+'?theme=classic');
   }
  }catch(e){result.interrupted.push({s:ed,mode,phase,type:e.name,line:lineno(e),navigationInterrupted:/execution context was destroyed|because of a navigation|frame was detached/i.test(e.message)})}
 }
 await p.context().close();
});
