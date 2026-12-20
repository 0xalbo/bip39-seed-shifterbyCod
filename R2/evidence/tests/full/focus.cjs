// Disposable Firefox fill diagnostic. Record equality only.
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const {firefox}=require('playwright');
const {spawnSync}=require('node:child_process');
const vectors=JSON.parse(spawnSync(process.env.OFFLINE_PYTHON,['-I','-B',path.join(__dirname,'oracle.py'),'--test-pipe'],{encoding:'utf8',input:'{"op":"vectors"}\n'}).stdout);
const expected=vectors['128'],output=process.argv[3];
const result={samples:[]};
async function run(){
 const b=await firefox.launch();result.version=b.version();
 async function sample(page,concurrent) {
  const row={page,concurrent,unexpected:0};result.samples.push(row);
  const uri=pathToFileURL(path.resolve(process.argv[2],'B2','release',page+'.html')).href;
  const c=await b.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,permissions:[]});
  await c.route('**/*',r=>{if(r.request().url().split('#')[0]===uri&&r.request().isNavigationRequest())return r.continue();row.unexpected++;return r.abort()});
  await c.routeWebSocket(/.*/,ws=>{row.unexpected++;ws.close()});
  const p=await c.newPage();p.on('pageerror',()=>row.unexpected++);p.setDefaultTimeout(25000);
  try {
   await p.goto(uri);
   await p.click('#clear');await p.click('#restore');
   const original=await p.inputValue('#words');
   row.differentExample=original!==expected;
   const record=async(label)=>{
    row[label]=await p.evaluate(([first,second])=>{
      const el=document.querySelector('#words'),out=document.querySelector('#phrase');
      return {focused:document.hasFocus(),visible:!document.hidden,fieldFocused:el===document.activeElement,original:el?.value===first,fixture:el?.value===second,outputOriginal:out?.textContent===first,outputFixture:out?.textContent===second};
    },[original,expected])
   };
   await record('initial');await p.fill('#words',expected);await record('afterFill');
   await p.check('#empty');await p.selectOption('#network','testnet');await record('beforeSubmit');
   if(await p.isEnabled('#derive')){
    await p.click('#derive');await p.waitForSelector('#reveal');
    await p.click('#reveal');await p.waitForSelector('#phrase');await record('revealed');
   }
   await p.click('#clear');
  }catch(err){row.interrupted=err.name}finally{await c.close()}
 }
 try{await Promise.all(['expert','workbench'].map(f=>sample(f,true)));await sample('expert',false)}finally{await b.close()}
}
run().catch(e=>result.error=e.name).finally(()=>fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n',{flag:'wx'}))
