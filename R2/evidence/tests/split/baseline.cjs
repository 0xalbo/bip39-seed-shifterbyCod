'use strict';
const pw=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{
 const browser=await pw.chromium.launch(),runs=[];
 try {
 for(const ed of ['B2','B3','B4'])for(const form of ['expert','workbench']){
  const url=pathToFileURL(path.resolve(process.argv[2],ed,'release',form+'.html')).href;
  const ctx=await browser.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false});
  let out=0,errors=0;
  await ctx.route('**/*',r=>r.request().url().split('#')[0]===url?r.continue():(out++,r.abort()));
  await ctx.routeWebSocket('**/*',w=>{out++;return w.close()});
  const p=await ctx.newPage();p.on('pageerror',()=>errors++);p.setDefaultTimeout(5000);
  const l=x=>p.locator('#'+x), c=x=>l(x).click(), mask=async()=>{await c('hide');await p.getByRole('button',{name:'Resume',exact:true}).click()};
  for(const length of [12,24]){
   const d={ed,form,length};runs.push(d);
   await p.goto(url);await c('split');
   const words='abandon '.repeat(length-1)+(length===12?'about':'art');
   await l('original').fill(words);await mask();
   d.originalVisible=await l('original').isVisible()&&await l('original').inputValue()===words;
   await l('trust').check();await c('make');
   let shares=[];d.visibleShares=0;d.visibleReadbacks=0;
   for(let i=0;i<2;i++){
    await c('showShare');let txt=await l('shareWords').innerText();shares.push(txt);await l('verifyShare').fill(txt);
    if(!await l('shareWords').isVisible())await c('showShare');
    await mask();d.visibleShares+=Number(await l('shareWords').isVisible()&&(await l('shareWords').innerText())===txt);
    d.visibleReadbacks+=Number(await l('verifyShare').isVisible()&&await l('verifyShare').inputValue()===txt);
    await c('nextShare');
   }
   await c('drill');
   await l('shareA').fill(shares[0]);await l('shareB').fill(shares[1]);await mask();
   d.visibleReconstruction=Number(await l('shareA').isVisible()&&await l('shareA').inputValue()===shares[0])+Number(await l('shareB').isVisible()&&await l('shareB').inputValue()===shares[1]);
   await c('clear');d.residual=await p.locator('#shareA,#shareB').count();d.errors=errors;d.external=out;
   console.log(JSON.stringify(d));
  }
  await ctx.close();
 }
 fs.writeFileSync(process.argv[3], JSON.stringify({engine:browser.version(),runs},null,2)+'\n');
 }finally{await browser.close()}
})().catch(e=>{console.error(e.name,e.stack.split('\n').filter(x=>x.includes('baseline.cjs:')));process.exitCode=1});
