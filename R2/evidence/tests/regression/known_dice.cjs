const {execFileSync}=require('node:child_process'),fs=require('node:fs'),{chromium}=require('playwright'),path=require('node:path'),{pathToFileURL}=require('node:url');
const fixtures=JSON.parse(execFileSync(process.env.OFFLINE_PYTHON,['-I','-B','known_dice.py','--test-pipe'],{stdio:['ignore','pipe','ignore']}));
(async()=>{
const b=await chromium.launch();
for(const release of ['Flexible-Dice']){
 const report={release,product:process.env.ENGINE||'chromium',version:b.version(),external:0,errors:0,results:[]};
 for(const edition of ['B2','B3','B4'])for(const page of ['expert','workbench']){
 const uri=pathToFileURL(path.resolve('targets',release,edition,'release',page+'.html')).href;
 const c=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,reducedMotion:'reduce'});
 await c.route('**/*',r=>{if(r.request().url()===uri)return r.continue();report.external++;return r.abort()});
 const p=await c.newPage();p.on('pageerror',()=>report.errors++);p.setDefaultTimeout(18000);
 const flex=edition==='B4'&&page==='expert'&&release==='Flexible-Dice';
 await p.goto(uri);
 for(const [bits,method,synthetic,reference] of fixtures){
 if(method!=='seed'&&!flex)continue;
 const row={edition,page,bits,method};report.results.push(row);
 try{
 await p.click('#clear');await p.click('#create'); if(await p.isVisible('#agree')){await p.check('#agree');await p.click('#enter')}
 await p.selectOption('#network','testnet'); await p.check('#empty'); await p.selectOption('#length',String(bits));await p.selectOption('#method','physical');
 if(flex)await p.check('#rule-'+method);
 await p.check('#review');await p.click('#begin');await p.fill('#first',synthetic);await p.fill('#second',synthetic);
 await p.click('#generate'); await p.waitForSelector('#reveal');row.hidden=await p.locator('#phrase').count()===0;
 await p.click('#reveal');row.matches=await p.locator('#phrase').evaluate((el,w)=>el.textContent===w,reference);
 await p.click('#clear');row.cleared=await p.locator('#phrase').count()===0;
 }catch(e){row.failed=e.name;break}
 }
 await c.close();
 }
 fs.writeFileSync('conversion-'+release+'.json',JSON.stringify(report,null,2)+'\n',{flag:'wx'});
 console.log(release,report.results.length,report.results.filter(x=>!(x.hidden&&x.matches&&x.cleared)),report.errors,report.external)
}
await b.close()
})().catch(e=>{console.log(e.name);process.exitCode=1})
