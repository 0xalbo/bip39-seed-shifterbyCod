const {webkit}=require('playwright'),{pathToFileURL}=require('node:url'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const b=await webkit.launch({headless:true,proxy:{server:'http://127.0.0.1:1'}}), rows=[];
 try{
 for(const mode of ['routed','objectExcluded','noRoute'])for(const revision of ['R1','R2']){
  const uri=pathToFileURL(path.join(process.argv[revision==='R1'?2:3],'B2/release/watch-only.html')).href;
  const c=await b.newContext({serviceWorkers:'block',permissions:[],acceptDownloads:false});
  const row={mode,revision,external:0,localBlobs:0,blocked:0,route:0,failed:[],errors:0,workers:0};rows.push(row);
  if(mode!=='noRoute')await c.route(mode==='routed'?'**/*':/^(?!blob:)/,r=>{row.route++;const u=r.request().url();if(u===uri||/^blob:(null|file:\/\/)?\/[0-9a-f-]{36}$/i.test(u))return r.continue();row.blocked++;return r.abort()});
  await c.routeWebSocket('**/*',s=>{row.external++;return s.close()});
  const p=await c.newPage();p.setDefaultTimeout(6000);p.on('pageerror',()=>row.errors++);p.on('worker',()=>row.workers++);p.on('request',r=>{if(r.url()===uri)return;if(r.url().startsWith('blob:'))row.localBlobs++;else row.external++});
  p.on('requestfailed',r=>row.failed.push(new URL(r.url()).protocol));
  try{
   await p.goto(uri);row.deniedConnections=await p.evaluate(()=>document.querySelector('meta[http-equiv="Content-Security-Policy" i]').content.includes("connect-src 'none'"));
   if(!row.deniedConnections)throw Error('unexpected policy');
   await p.getByRole('button',{name:'Load public BIP84 example'}).click();await p.locator('#derive').click();
   await p.locator('.address,.fault').first().waitFor({timeout:5000}).catch(()=>{});
   row.errorVisible=await p.locator('.fault').isVisible();row.workerError=await p.locator('.fault').evaluateAll(es=>es.some(e=>/worker|local|browser|unsupported/i.test(e.textContent)));row.derived=await p.locator('.address').count();
  }catch(e){row.stop=e.name}
  await c.close()
 }
 }finally{await b.close();fs.writeFileSync(process.argv[4],JSON.stringify({engine:'webkit',version:b.version(),rows},null,1)+'\n',{flag:'wx'})}
})().catch(e=>{console.error(e.name);process.exitCode=1})
