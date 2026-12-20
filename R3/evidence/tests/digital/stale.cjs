const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),fs=require('node:fs');
const [root,file,...pages]=process.argv.slice(2);
const report={rows:[],external:0,exceptions:0};
(async()=>{
 const b=await chromium.launch({headless:true});report.engine=b.version();
 try{
 for (const pair of pages.length?pages:['B2','B3','B4'].flatMap(e=>[e+'/expert',e+'/workbench'])){
 const [ed,f]=pair.split('/'),r={ed,f};report.rows.push(r);
 const url=pathToFileURL(root+'/'+ed+'/release/'+f+'.html').href;
 const c=await b.newContext({offline:true,permissions:[],acceptDownloads:false,serviceWorkers:'block'});
 await c.route('**/*',q=>q.request().url()===url?q.continue():(report.external++,q.abort()));await c.routeWebSocket('**/*',s=>{report.external++;s.close()});
 const p=await c.newPage();p.setDefaultTimeout(15000);
 p.on('pageerror',()=>report.exceptions++);
 await p.goto(url);await p.waitForSelector('#create');
 Object.assign(r,await p.evaluate(async()=>{
 const el=id=>document.getElementById(id),click=id=>el(id).click();
 click('create');if(el('agree')){click('agree');click('enter')}
 for (const [id,value] of [['length','128'],['method','digital']]) {
   el(id).value=value;el(id).dispatchEvent(new Event('change',{bubbles:true}));
 }
 click('empty');click('review');click('begin');if(el('add-count'))el('add-count').value='55';
 // Deliberately rejected, disposable boundary fixture. No wallet can be created from it.
 let counter=0;
 Object.defineProperty(crypto,'getRandomValues',{value:b=>{
   for(let i=0;i<b.length;i++)b[i]=5+6*((counter+i)%42);counter++;
   return b;
 }});
 let deny;
 Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((yes,no)=>deny=no)}});
 click('batch');
 const old=el('digital-record'),face=el('digital-face');
 if(old.textContent.replace(/\s/g,'')!=='6'.repeat(55))return {ready:false};
 click('copy-digital');click('confirm-roll-copy');click('generate');deny();await Promise.resolve();
 return {ready:true,rejected:/Batch rejected/.test(document.body.innerText),present:!!document.querySelector('#digital-record,.roll-manual'),oldVisible:!!old.getClientRects().length,detached:!old.isConnected,oldText:!!old.textContent,faceText:!!face.textContent};
 }));
 await c.close();
 }
 }finally{await b.close();fs.writeFileSync(file,JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(report.rows)}
})().catch(e=>{console.log(e.name);process.exitCode=1});
