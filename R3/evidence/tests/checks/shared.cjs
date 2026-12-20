'use strict';
// Local-only layout and keyboard checks. Never write field values or page content.
const pw=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const [editionRoot,revision,engine,output]=process.argv.slice(2);
if(!editionRoot||!/^R[123]$/.test(revision)||!['chromium','webkit','firefox'].includes(engine)||!output||fs.existsSync(output))throw Error('Specify fresh output, verified extraction path, revision and engine');
const root=pathToFileURL(path.resolve(editionRoot)).href+'/';
const areas=['B2','B3','B4'], pages=['index.html',...areas.flatMap(n=>['index.html',...['workbench','watch-only','expert','wallet-record','recovery-card'].map(s=>'release/'+s+'.html')].map(s=>n+'/'+s))];
const discardProxy=engine==="webkit"&&process.env.WEBKIT_LOCAL_PROXY==="1";
const result={discardProxy,revision,engine,host:process.platform,localFilesOnly:true,offlineEmulation:engine!=='webkit',external:0,exceptions:0,sockets:0,csp:0,rows:[],interrupted:[]};
const save=()=>fs.writeFileSync(output,JSON.stringify(result,null,1)+'\n',{flag:'wx'});
async function run(body){
 let browser;
 try{
  browser=await pw[engine].launch({headless:true,...discardProxy?{proxy:{server:'http://127.0.0.1:1'}}:{}});result.version=browser.version();
  const setup=async(opts={},allowed=[root],allowLocalObject=false)=>{
   const ctx=await browser.newContext({viewport:{width:1280,height:900},offline:result.offlineEmulation,serviceWorkers:'block',permissions:[],acceptDownloads:false,reducedMotion:'reduce',...opts});
   // In WebKit, enabling route interception makes blob worker loads fail even
   // when continued. For that control, retain the deny proxy and independent
   // observations on the same local HTML with its original CSP.
   if(discardProxy)ctx.on('request',req=>{
    const url=req.url();
    if(allowed.some(v=>url.startsWith(v)))return;
    if(allowLocalObject&&/^blob:(null|file:\/\/)?\/[0-9a-f-]{36}$/i.test(url)){result.localObjects=(result.localObjects||0)+1;return}
    result.external++;
   });else await ctx.route('**/*',r=>{const req=r.request();
    if(allowed.some(v=>req.url().startsWith(v)))return r.continue();
    // WebKit also sends local worker objects through the route API.
    if(allowLocalObject&&engine==='webkit'&&req.resourceType()==='xhr'&&/^blob:(null|file:\/\/)?\/[0-9a-f-]{36}$/i.test(req.url())){
      result.localObjects=(result.localObjects||0)+1;return r.continue()
    }
    result.external++;return r.abort()});
   await ctx.routeWebSocket('**/*',s=>{result.sockets++;return s.close()});
   const p=await ctx.newPage();p.setDefaultTimeout(12000);
   p.on('pageerror',()=>result.exceptions++);p.on('console',m=>{if(m.type()==='error'&&/content.security.policy|refused to execute/i.test(m.text()))result.csp++});
   return p;
  };
  await body({setup,result});
 }catch(e){result.interrupted.push({stage:'global',error:e.name,line:lineno(e)});process.exitCode=1}
 finally{if(browser)await browser.close();save();console.log(engine,result.rows.length,'interruptions',result.interrupted.length, 'external',result.external,'exceptions',result.exceptions,'sockets',result.sockets,'csp',result.csp)}
}
const lineno=e=>e.stack?.match(/(?:layout|shared|dialogs|navigate)\.cjs:(\d+)/)?.[1]||null;
const settle=p=>p.evaluate(async()=>{await document.fonts.ready;return document.documentElement.scrollWidth});
const visit=async(p,u)=>{await p.goto(u);if(/(expert|workbench|watch-only)\.html/.test(u))await p.locator('#hide').waitFor();await settle(p)};
const inspect=async p=>p.evaluate(()=>{
 const D=document, modal=D.querySelector('dialog[open]'), within=modal||D;
 const controls=[...within.querySelectorAll('a[href],input,textarea,button,summary,select,[tabindex="0"]')].filter(e=>{
   if(!e.checkVisibility?.({checkVisibilityCSS:true})&&!e.getBoundingClientRect().height)return false;
   if(e.closest('[inert],[hidden]')||getComputedStyle(e).visibility!=='visible')return false;
   for(let d=e.parentElement;d;d=d.parentElement)if(d.matches('details:not([open])')&&!d.querySelector(':scope>summary')?.contains(e))return false;
   return true;
 });
 const stats={width:innerWidth,scroll:D.documentElement.scrollWidth,controls:controls.length,badAria:0,hiddenFocusable:0,overflow:0,clip:0,dialogOverflow:0};
 for(const e of controls){
  const r=e.getBoundingClientRect();
  if(r.left<-1||r.right>innerWidth+1)stats.overflow++;
  if(e.matches('button,select,a')&&e.clientWidth>0&&e.scrollWidth-e.clientWidth>2)stats.clip++;
  if(e.closest('[aria-hidden=true]')&&e.tabIndex>=0&&!e.disabled)stats.hiddenFocusable++;
  for(const a of ['aria-controls','aria-describedby','aria-labelledby','aria-errormessage'])for(const id of (e.getAttribute(a)||'').split(/\s+/))if(id&&!D.getElementById(id))stats.badAria++;
 }
 if(modal){const r=modal.getBoundingClientRect();if(r.top< -1||r.bottom>innerHeight+1||modal.scrollWidth>modal.clientWidth+1)stats.dialogOverflow++}
 return stats;
});
const status=s=>s.scroll<=s.width+1&&['overflow','clip','badAria','hiddenFocusable','dialogOverflow'].every(k=>!s[k]);
const ax=async p=>{
 // Use Chromium's browser accessibility tree. Never export strings, node IDs or text values.
 if(engine!=='chromium')return null;
 const client=await p.context().newCDPSession(p);
 try{
  const {nodes}=await client.send('Accessibility.getFullAXTree');
  const tested=nodes.filter(n=>!n.ignored&&/^(button|checkbox|combobox|dialog|link|radio|slider|spinbutton|switch|textbox|DisclosureTriangle)$/.test(n.role?.value));
  return {roles:tested.length,unnamed:tested.filter(n=>!n.name?.value?.trim()).map(n=>n.role.value)};
 }finally{await client.detach()}
};
const stop=p=>p.evaluate(()=>{
 const e=document.activeElement,dlg=document.querySelector('dialog[open]');
 if(!e||e===document.body)return null;
 const s=getComputedStyle(e),r=e.getBoundingClientRect();
 const x=Math.max(1,Math.min(innerWidth-1,(r.left+r.right)/2)),y=Math.max(1,Math.min(innerHeight-1,(r.top+r.bottom)/2));
 return {el:e.localName,hidden:!!e.closest('[inert],[hidden],[aria-hidden=true]')||!r.width||!r.height||s.visibility!=='visible',outside:!!dlg&&!dlg.contains(e),covered:!e.contains(document.elementFromPoint(x,y)),outline:s.outlineStyle!=='none'||s.boxShadow!=='none'};
});
module.exports={root,pages,areas,engine,revision,run,visit,stop,settle,inspect,status,ax,lineno};
