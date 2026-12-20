'use strict';
// Parse distributed JavaScript as data. Include the literal and template Blob payloads.
const fs=require('fs'),p=require('path'),crypto=require('crypto'),acorn=require('acorn'),assert=require('node:assert/strict');
const [base,app,out]=process.argv.slice(2), sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages=['index.html',...['B2','B3','B4'].flatMap(ed=>[ed+'/index.html',...['expert','workbench','watch-only','wallet-record','recovery-card'].map(t=>ed+'/release/'+t+'.html')])];
const scan=html=>{
 const data={scripts:0,styles:0,workers:[],functions:0,flagged:{},review:{},controls:{}};
 const api=new Set('fetch WebSocket EventSource XMLHttpRequest WebTransport RTCPeerConnection sendBeacon importScripts serviceWorker localStorage sessionStorage indexedDB openDatabase caches cookie console eval SharedWorker'.split(' '));
 const count=new Set('Worker Blob postMessage terminate createObjectURL revokeObjectURL history location hash search pushState replaceState clipboard writeText readText print download mediaDevices permissions usb hid bluetooth serial'.split(' '));
 function parse(js,isWorker){
  const ast=acorn.parse(js,{ecmaVersion:'latest'});
  function walk(n) {
   if (!n||!n.type)return;
   if(n.type==='Identifier'){
    if(api.has(n.name))data.flagged[n.name]=(data.flagged[n.name]||0)+1;
    if(count.has(n.name))data.review[n.name]=(data.review[n.name]||0)+1;
   }
   if(/^Import/.test(n.type))data.flagged.import=true;
   if(n.type.includes('Function'))data.functions++;
   if(n.type==='NewExpression'&&n.callee?.name==='Blob'){
    const [contents,settings]=n.arguments;
    if(settings?.properties?.some(x=>x.value?.value==='text/javascript')){
     const item=contents.elements[0];assert.equal(contents.elements.length,1);
     assert(!isWorker&&!item.expressions?.length);
     const worker=item.value??item.quasis[0].value.cooked;
     data.workers.push({kind:item.type,sha256:sha(worker)});parse(worker,true);
    }
   }
   for(let k of Object.keys(n)){
    const child=n[k];if(Array.isArray(child))for(let c of child)walk(c);else if(typeof child==='object')walk(child);
   }
  }
  walk(ast)
 }
 for(const [,tag,s] of html.matchAll(/<(script|style)\b[^>]*>([\s\S]*?)<\/\1\s*>/gi)){
  if(tag==='script'){data.scripts++;parse(s,false)}
  else{data.styles++;assert(!/@import|url\(\s*['"]?(?:https?:)?\/\//i.test(s))}
 }
 assert.equal(data.workers.length,data.review.Worker||0);
 for(const literal of ['Wallet Lab','Send offline','Inspect private key','Inspect one private key','hardware wallet','Sign transaction','Read QR code','Show public key QR']){
   data.controls[literal]=html.split(literal).length-1;
 }
 return data
};
const results={acorn:acorn.version,files:{},totalWorkers:0,unchangedWorkers:0,blocks:0,functions:0};
for(const file of pages){
 const old=scan(fs.readFileSync(p.join(base,file),'utf8')),now=scan(fs.readFileSync(p.join(app,file),'utf8'));
 for(const key of ['workers','controls','flagged','review'])assert.deepEqual(old[key],now[key],file+' '+key);
 results.files[file]=now;results.totalWorkers+=now.workers.length;results.unchangedWorkers+=old.workers.length;
 results.blocks+=now.scripts+now.styles;results.functions+=now.functions;
 if(Object.keys(now.flagged).length)console.log(file,now.flagged)
}
assert.equal(results.totalWorkers,23);assert.equal(results.blocks,48);
console.log(results.totalWorkers,results.functions,results.blocks);fs.writeFileSync(out,JSON.stringify(results,null,2)+'\n');
