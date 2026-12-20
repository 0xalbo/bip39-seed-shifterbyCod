'use strict';
const {chromium,firefox,webkit}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const root=process.env.APP_ROOT;
if(!root)throw new Error("Set APP_ROOT to the directory that contains the three editions.");
const getURL=(name)=>pathToFileURL(path.join(root,name)).href;
function preflight(){
  const files=['index.html',...['B2','B3','B4'].flatMap(e=>[e+'/index.html',...['workbench','expert','watch-only','recovery-card','wallet-record'].map(f=>e+'/release/'+f+'.html')])];
  return files.map(file=>{
    const data=fs.readFileSync(path.join(root,file),'utf-8');
    const result={
      defaultNone:data.includes("default-src 'none'"),
      connectionsNone:data.includes("connect-src 'none'"),
      formsNone:data.includes("form-action 'none'"),
      externalResources:/\s(?:src|href)\s*=\s*["'](?:https?:)?\/\//i.test(data),
      storageAPIs:/\b(?:localStorage|sessionStorage|indexedDB|caches\.|document\.cookie|navigator\.storage|serviceWorker)\b/.test(data),
      networkAPIs:/\b(?:WebSocket|XMLHttpRequest|fetch\s*\(|sendBeacon)\b/.test(data),
      clipboardRead:/\bclipboard\\?\.read/.test(data)
    };
    if(!result.defaultNone||!result.connectionsNone||!result.formsNone||result.externalResources) throw Error('Check changed offline policy before testing');
    return {file,...result}
  })
}
async function session(engine=process.env.ENGINE||'chromium'){
  const stat=preflight();
  const browser=await ({chromium,firefox,webkit})[engine].launch({headless:true});
  async function visit(file){
    const context=await browser.newContext({offline:true,acceptDownloads:false,serviceWorkers:'block',permissions:[],viewport:{width:1300,height:820}});
    const events={externalAttempts:0,errors:0,clipboardReads:0,clipboardWrites:0,hardwareRequests:0,downloads:0,dialogs:0,storageWrites:0};
    const url=getURL(file);
    await context.route('**/*',r=>{
      const u=r.request().url().split(/[?#]/)[0];
      if(u===url||u.startsWith('blob:')||u.startsWith('data:'))return r.continue();
      events.externalAttempts++;
      return r.abort();
    });
    await context.exposeBinding('observeAuditEvent',(_,e)=>{if(Object.hasOwn(events,e))events[e]++});
    await context.addInitScript(()=>{
      const reject=e=>async()=>{await observeAuditEvent(e);throw new DOMException('Not allowed','NotAllowedError')};
      Object.defineProperty(navigator,'clipboard',{value:{read:reject('clipboardReads'),readText:reject('clipboardReads'),write:reject('clipboardWrites'),writeText:reject('clipboardWrites')}});
      Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:reject('hardwareRequests')}});
      for(const key of ['hid','usb','serial','bluetooth'])Object.defineProperty(navigator,key,{value:{requestDevice:reject('hardwareRequests'),requestPort:reject('hardwareRequests')}});
      document.execCommand=()=>false;
      for(const action of ['cut','copy','paste'])document.addEventListener(action,e=>e.preventDefault(),true);
      const st=Storage.prototype.setItem;Storage.prototype.setItem=function(...args){observeAuditEvent('storageWrites');return st.apply(this,args)};
    });
    const page=await context.newPage();
    page.setDefaultTimeout(14000);
    page.on('pageerror',()=>events.errors++);
    page.on('dialog',d=>{events.dialogs++;d.dismiss()});
    page.on('download',d=>{events.downloads++;d.cancel()});
    await page.goto(url);
    async function storage(){
      return await page.evaluate(async()=>{
        function count(fn){try{return fn()}catch{return 'unavailable'}}
        async function number(fn){try{return (await fn()).length}catch{return 'unavailable'}}
        return {local:count(()=>localStorage.length),session:count(()=>sessionStorage.length),cookiePresent:count(()=>Boolean(document.cookie)),idb:await number(()=>indexedDB.databases()),caches:await number(()=>caches.keys())};
      });
    }
    const button=name=>page.getByRole('button',{name,exact:typeof name==='string'});
    const click=selector=>page.locator(selector).click();
    const controls=()=>page.evaluate(()=>[...document.querySelectorAll('h1,h2,input,textarea,button,summary,select,dialog')].filter(e=>e.getClientRects().length).map(e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(e.matches('input,textarea')?'['+e.type+']':e.matches('select,dialog')?'':' '+e.innerText.split('\n')[0].slice(0,75))).join(' | '));
    return {context,page,events,storage,button,click,controls,close:()=>context.close()};
  }
  return {browser,visit,stat};
}
module.exports={session,preflight};
