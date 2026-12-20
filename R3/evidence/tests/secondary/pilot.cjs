// Simulated elapsed time for deliberately requested physical and hybrid reviews.
const pw=require('playwright'),path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto'),url=require('node:url');
const [root,output,engine='chromium',scope='all']=process.argv.slice(2);
if(!root||!output||fs.existsSync(output))throw Error('Supply root and fresh output path');
(async()=>{
 const b=await pw[engine].launch({headless:true});
 const report={engine,version:b.version(),blocked:0,errors:0,rows:[]};
 const save=()=>fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
 try{
 for(const edition of ['B2','B3','B4'])for(const form of ['expert','workbench']){
  if(scope==='pilot'&&(edition!=='B2'||form!=='expert'))continue;
  const file=path.resolve(root,edition,'release',form+'.html'),uri=url.pathToFileURL(file).href;
  const digest=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  const c=await b.newContext({offline:engine!=='webkit',permissions:[],serviceWorkers:'block',acceptDownloads:false});
  await c.route('**/*',r=>r.request().url()===uri?r.continue():(report.blocked++,r.abort()));
  await c.routeWebSocket('**/*',s=>{report.blocked++;s.close()});
  await c.addInitScript(()=>{
   Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((_,reject)=>window.deny=()=>reject(Error('mock')))}});
   for(const k of ['usb','hid','serial','bluetooth','mediaDevices'])Object.defineProperty(navigator,k,{value:undefined});
  });
  const p=await c.newPage();p.setDefaultTimeout(17000);p.on('pageerror',()=>report.errors++);
  await p.clock.install();
  const a=id=>p.locator('#'+id),click=id=>a(id).click();
  for(const method of ['physical','hybrid'])for(const field of ['first','second']){
   const item={edition,form,digest,method,field};report.rows.push(item);
   try{
    await p.goto(uri);await click('create');if(await a('agree').isVisible()){await a('agree').check();await click('enter');}
    await a('length').selectOption('128');await a('method').selectOption(method);
    await a('empty').check();await a('review').check();await click('begin');
    await a(field).fill(('1234564326513').repeat(5).slice(0,55));
    await click('review-'+field);
    item.reviewStarted=await p.locator('#dice-review-panel .roll-value').isVisible();
    await click('copy-rolls');await click('confirm-roll-copy');
    await p.clock.fastForward(10000);await p.evaluate(()=>window.deny());
    await p.locator('.roll-manual').waitFor({state:'visible'});
    const sample=()=>p.evaluate(()=>({manual:!!document.querySelector('.roll-manual')?.value,visible:!!document.querySelector('.roll-manual')?.getClientRects().length,review:!!document.querySelector('#dice-review-panel .roll-value')?.getClientRects().length,clearField:['first','second'].some(k=>document.getElementById(k).type==='text')}));
    item.at10=await sample();
    await p.clock.fastForward(21000);item.at31=await sample();
    await p.clock.fastForward(11000);item.at42=await sample();
    item.retired=!Object.values(item.at31).some(Boolean)&&!Object.values(item.at42).some(Boolean);
    await click('clear');item.complete=true;
   }catch(e){item.failure=e.name;item.line=Number(e.stack.match(/secondary-copy\.cjs:(\d+)/)?.[1]||0)}
   save();
  }
  await c.close();
 }
 }finally{await b.close();save()}
 console.log(engine,report.rows.length,report.rows.filter(x=>x.complete).length,report.rows.filter(x=>x.retired).length);
})().catch(e=>{console.log(e.name);process.exitCode=1});
