'use strict';
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
(async()=>{
const [folder,output]=process.argv.slice(2),url=pathToFileURL(path.resolve(folder)).href+'/';
const report={rows:[],unexpected:0};
const b=await chromium.launch({headless:true});
try{
 for(const colorScheme of ['light','dark']){
  const c=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,colorScheme});
  await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():(report.unexpected++,r.abort()));
  await c.routeWebSocket('**/*',s=>{report.unexpected++;s.close()});
  const p=await c.newPage();
  p.on('pageerror',()=>report.unexpected++);
  for(const edition of ['B2','B3','B4'])for(const form of ['recovery-card','wallet-record']){
   await p.goto(url+edition+'/release/'+form+'.html');
   for(const width of [320,360,768,1280]){
    await p.setViewportSize({width,height:640});
    const row=await p.evaluate(()=>{
      const e=document.querySelector('#theme'),s=getComputedStyle(e);
      return {mode:e.value,edge:s.borderTopColor,face:s.backgroundColor,paper:getComputedStyle(document.documentElement).backgroundColor};
    });
    report.rows.push({edition,form,colorScheme,width,...row});
   }
  }
  await c.close();
 }
}finally{await b.close()}
console.log(report.rows.length,report.rows.filter(r=>r.edge==='rgba(0, 0, 0, 0)').length);
fs.writeFileSync(output,JSON.stringify(report)+'\n',{flag:'wx'});
})().catch(e=>{console.error(e.name);process.exitCode=1});
