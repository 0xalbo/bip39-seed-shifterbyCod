const pw=require("playwright"), fs=require("node:fs"), path=require("node:path"), url=require("node:url"),crypto=require("node:crypto");
(async()=>{
const [product,build]=process.argv.slice(2), root=path.resolve('targets',build),uri=url.pathToFileURL(root).href+'/';
const browser=await pw[product].launch({headless:true});
const context=await browser.newContext({offline:false,serviceWorkers:'block',permissions:[],acceptDownloads:false});
let external=0,exceptions=0,cspErrors=0,sockets=0;
await context.route('**/*',route=>{if(route.request().url().startsWith(uri))return route.continue();external++;return route.abort()});
const p=await context.newPage();
p.on('pageerror',()=>exceptions++);p.on('websocket',()=>sockets++);p.on('console',m=>{if(m.type()==='error'&&/content.security.policy|refused to execute/i.test(m.text()))cspErrors++});
p.setDefaultTimeout(18000);
const pages=['index.html',...[2,3,4].flatMap(n=>['index.html',...['workbench','watch-only','expert','wallet-record','recovery-card'].map(s=>'release/'+s+'.html')].map(s=>'B'+n+'/'+s))];
let rows=[],trips=[];
try{
 for(let s of pages){
   const t=Date.now(), h=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,s))).digest('hex');
   const row={s,sha256:h,probes:[]};
   try{
    await p.goto(uri+s+'?theme=classic');
    await p.waitForLoadState('load');
    if(/expert|workbench|watch-only/.test(s))await p.waitForFunction(()=>document.body.innerText.length>150);
    for (let [w,mode] of [[320,'classic'],[1280,'dark']]){
      await p.setViewportSize({width:w,height:800});
      const sel=p.locator('#theme');
      if(mode!=='classic'&&await sel.count()&&await sel.isVisible())await sel.selectOption(mode);
      await p.evaluate(()=>new Promise(a=>requestAnimationFrame(()=>requestAnimationFrame(a))));
      const info=await p.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,theme:document.documentElement.dataset.theme,picker:document.getElementById('theme')?.value||null,words:document.body.innerText.length>150,items:document.querySelectorAll('a[href],input,button').length}));
      row.probes.push({...info,requested:mode});
    }
   }catch(e){row.problem=e.name}
   rows.push({...row,ms:Date.now()-t});
 }
 for(const id of ['B2','B3','B4']){
  const r={id};try{
   await p.goto(uri+'index.html');await p.locator('#theme').selectOption('classic');
   const chosen=p.locator('.main-link[data-folder="'+id+'"]');
   await chosen.click();await p.waitForURL(u=>u.pathname.endsWith('/'+id+'/index.html'));
   r.edition=await p.evaluate(()=>document.documentElement.dataset.theme==='classic');
   await p.locator('a[href^="release/expert.html"]').click();
   await p.waitForURL(u=>u.pathname.endsWith('/'+id+'/release/expert.html'));
   r.expert=await p.evaluate(()=>document.documentElement.dataset.theme==='classic');
  }catch(e){r.problem=e.name}
  trips.push(r);
 }
}finally{
 const result={product,version:browser.version(),build,host:process.platform,mode:'isolated file URL, guarded external requests only',external,exceptions,cspErrors,sockets,rows,trips};
 fs.writeFileSync('guarded-launch-'+product+'-'+build+'.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
 console.log(product,build,rows.length,external,exceptions,cspErrors,sockets,JSON.stringify(trips));
 console.log(rows.filter(r=>r.problem||r.probes.some(x=>x.width<x.scroll||!x.words||x.theme!=x.requested)).map(r=>[r.s,r.problem,r.probes.map(x=>[x.scroll,x.theme,x.picker,x.words])]));
 await browser.close()
}
})().catch(e=>{console.error(e.name);process.exitCode=1})
