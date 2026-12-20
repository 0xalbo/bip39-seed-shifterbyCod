'use strict';
// Real clock only. Cover a draft after user reset, then let the session end.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,Math.max(ms,0)));
(async()=>{
 const [root,out,mode]=process.argv.slice(2),pilot=mode==='pilot';
 const b=await chromium.launch({headless:true});
 const report={type:pilot?'pilot only':'wall clock',engine:'chromium',version:b.version(),rows:[],errors:0,external:0};
 const save=()=>fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 const runs=[];
 async function prepare(ed,form,action){
   const u=pathToFileURL(path.resolve(root,ed,'release',form+'.html')).href,ctx=await b.newContext({offline:true,permissions:[],serviceWorkers:'block',acceptDownloads:false});
   await ctx.route('**/*',r=>r.request().url().split('#')[0]===u?r.continue():(report.external++,r.abort()));
   await ctx.routeWebSocket('**/*',s=>{report.external++;s.close()});
   const p=await ctx.newPage();p.setDefaultTimeout(12000);p.on('pageerror',()=>report.errors++);
   await p.goto(u);
   const row={ed,form,action,observations:[]};report.rows.push(row);
   const split=action==='Extend';
   await p.click(split?'#split':'#legacy');
   const field=p.locator(split?'#original':'.legacy textarea'),original=await field.inputValue();
   if(!original.length)throw Error('empty demo');
   if(!split)await p.click('#hide');
   const sample=async(start,label)=>{
     const state=await p.evaluate(({split,original})=>{
       const visible=e=>!!e?.getClientRects().length;
       const el=document.querySelector(split?'#original':'.legacy textarea');
       return {foreground:document.visibilityState==='visible',cover:visible(document.querySelector('dialog[open][aria-label="Screen hidden"]')),
        draft:!!el&&el.value===original,visible:visible(el),reveal:visible(document.querySelector(split?'#show-original':'#show-legacy-draft')),
        home:visible(document.querySelector('#split'))&&!el,expired:document.body.innerText.includes('Session expired')};
     },{split,original});
     row.observations.push({label,elapsedMs:Date.now()-start,...state});
   };
   const start=Date.now();
   await sample(start,'before');
   runs.push(async()=>{
     if(!pilot)await sleep(start+25000-Date.now());
     if(split)await p.click('#extend');else await p.getByRole('button',{name:'Resume',exact:true}).click();
     const at=Date.now();row.resetAfterMs=at-start;await sample(at,'reset');save();
     if(pilot)return;
     for(const sec of [50,580,594,606,640,880,894,906,915]){
      await sleep(at+sec*1000-Date.now());await sample(at,sec);save();
     }
     const [initial,reset,...times]=row.observations;
     row.passed=initial.draft&&initial.cover!==split&&reset.draft&&!reset.cover&&reset.visible===split&&reset.reveal!==split&&
       times.every(x=>x.foreground&&(x.label<600?x.draft&&x.visible===split&&!x.cover&&x.reveal!==split:x.label<900?
         x.draft&&x.cover&&!x.visible:!x.cover&&!x.visible&&x.home&&x.expired));
     save();await ctx.close();
   });
 }
 try{
  for(let ed of ['B2','B3','B4'])for(let f of ['expert','workbench'])for(let q of ['Extend','Resume'])await prepare(ed,f,q);
  await Promise.all(runs.map(run=>run()));
  if(!pilot&&(!report.rows.every(r=>r.passed)||report.errors||report.external))process.exitCode=1;
 } finally {save();await b.close()}
})().catch(e=>{console.error(e.name,e.stack.match(/idle.cjs:\d+/)?.[0]);process.exitCode=1})
