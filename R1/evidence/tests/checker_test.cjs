const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{const b=await chromium.launch(),context=await b.newContext({offline:true,serviceWorkers:'block',permissions:[]});let faults=0,signals=0;
const t=pathToFileURL(path.join(process.env.Z,'Check-Codex.html')).href;
await context.route('**/*',r=>{if(r.request().url()===t)return r.continue();signals++;return r.abort()});
const p=await context.newPage();p.on('pageerror',()=>faults++);p.setDefaultTimeout(9000);
await p.goto(t);
let cases=[];
for (const release of ['Themes','Flexible-Dice']){
 const dir=path.resolve('targets',release);
 await p.setInputFiles('#folder',dir);
 await p.waitForFunction(()=>document.querySelector('#out h2')&&!document.querySelector('button:disabled'));
 const info=await p.locator('#out h2').innerText();
 cases.push([release,info,await p.locator('#out code').count()]);
 await p.setInputFiles('#single',path.join(dir,'index.html'));
 await p.waitForFunction(()=>document.querySelector('#out h2')&&!document.querySelector('button:disabled'));
 cases.push([release,await p.locator('#out h2').innerText()]);
}
const mix=await p.evaluate(async()=>{
const some=Object.values(db)[0], all=db.Themes;
const changed={...all,'B4/release/expert.html':some['B4/release/expert.html']};
const result=names(pages,changed);
const decoy={name:'other.zip',webkitRelativePath:'test/other.zip',size:1,arrayBuffer(){window.readUnrelated=true;throw Error()}};
await check([decoy],false);
return {mixedRejected:!result.length,ignored:!window.readUnrelated,emptyBlocked:out.textContent.includes('No matching app files found'),knownSets:Object.keys(db).every(s=>names(pages,db[s]).length===1)}
});
console.log({cases,mix,faults,signals});fs.writeFileSync('identity-test.json',JSON.stringify({cases,mix,faults,signals},null,2));await b.close()})().catch(e=>{console.error(e.name);process.exit(1)})
