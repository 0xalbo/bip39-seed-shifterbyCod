'use strict';
const {firefox}=require('playwright'),{pathToFileURL}=require('url'),path=require('path'),fs=require('fs');
const [root,dest]=process.argv.slice(2);
(async()=>{
 if(!root||!dest||fs.existsSync(dest))throw Error();
 const b=await firefox.launch(),rows=[];
 try{
 const make=async form=>{
  const u=pathToFileURL(path.resolve(root,'B2/release/'+form+'.html')).href;
  const p=await b.newPage({offline:true,permissions:[],serviceWorkers:'block'});p.setDefaultTimeout(30000);
  await p.route('**/*',r=>r.request().url().split('#')[0]===u?r.continue():r.abort());await p.routeWebSocket('**/*',w=>w.close());
  await p.clock.install();await p.goto(u);await p.click('#split');return p;
 };
 const parallel=await Promise.all(['expert','workbench'].map(make));
 const observe=async(p,mode)=>{
  const input='abandon '.repeat(23)+'art',row={mode};rows.push(row);
  await p.fill('#original',input);
  row.before=await p.evaluate(input=>{const f=document.getElementById('original');return {focused:document.hasFocus(),exact:f.value===input,count:f.value.split(' ').length}},input);
  for(let i=0;i<2;i++){
   await p.click('#hide');await p.getByRole('button',{name:'Resume',exact:true}).click();
  }
  row.after=await p.evaluate(input=>{const f=document.getElementById('original');return {covered:!!f.closest('[hidden]'),explicitControl:!!document.getElementById('show-original'),exact:f.value===input,count:f.value.split(' ').length}},input);
  await p.click('#show-original');await p.fill('#original','');await p.locator('#original').pressSequentially('aba');
  row.prefix=await p.evaluate(()=>({inputExact:document.getElementById('original').value==='aba',offers:document.querySelectorAll('.word-choice').length}));
  await p.close();
 };
 await Promise.all(parallel.map(p=>observe(p,'concurrent')));
 await observe(await make('expert'),'serial');
 }finally{await b.close();fs.writeFileSync(dest,JSON.stringify(rows,null,2)+'\n');console.log(rows)}
})().catch(e=>{console.log(e.name,e.stack.match(/delivery.cjs:[0-9:]+/g));process.exit(1)})
