const {webkit}=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{ const b=await webkit.launch();const results=[];
for (const offline of [true,false]) for (const f of ['control.html','targets/Themes/index.html','targets/Flexible-Dice/index.html']){
 const u=pathToFileURL(path.resolve(f)).href;
 const c=await b.newContext({offline,serviceWorkers:'block',permissions:[]});
 await c.route('**/*',r=>r.request().url()===u?r.continue():r.abort());const p=await c.newPage();let row={file:f,offline,version:b.version()};
 try{await p.goto(u,{timeout:8000});row.opened=await p.evaluate(()=>!!document.body.innerText.length)}catch(e){row.opened=false;row.error=e.name;row.networkError=/offline|network|internet|connect/i.test(e.message)}
 results.push(row);await c.close()
}await b.close();fs.writeFileSync('webkit-control.json',JSON.stringify(results,null,2));console.log(results)})()
