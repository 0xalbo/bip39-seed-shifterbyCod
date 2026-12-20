const {chromium}=require('playwright'), path=require('node:path'), {pathToFileURL}=require('node:url'), fs=require('node:fs');
(async()=>{
const browser=await chromium.launch({headless:true});
const px=mm=>Math.round(mm*96/25.4);
const params={A4:[px(210-26),px(297-24)],Letter:[px(215.9-26),px(279.4-24)]};
const results={engine:browser.version(),offline:true,printCSS:true,printablePixels:params,requestsBlocked:0,errors:0,rows:[]};
try{
for(const release of ['Themes','Flexible-Dice'])for(const build of ['B2','B3','B4'])for(const form of ['recovery-card','wallet-record']){
 let uri=pathToFileURL(path.resolve(__dirname,'../targets',release,build,'release',form+'.html')).href+'?theme=dark';
 const ctx=await browser.newContext({offline:true,permissions:[],serviceWorkers:'block',acceptDownloads:false});
 await ctx.route('**/*',r=>{if(r.request().url()===uri)return r.continue();results.requestsBlocked++;return r.abort()});
 await ctx.routeWebSocket('**/*',r=>{results.requestsBlocked++;r.close()});
 const p=await ctx.newPage();p.on('pageerror',()=>results.errors++);p.setDefaultTimeout(3000);
 const row={release,build,form};results.rows.push(row);
 try{
 await p.goto(uri);await p.evaluate(()=>document.fonts.ready.then(()=>true));
 const example=build!=='B2'&&form==='recovery-card';
 Object.assign(row,await p.evaluate(({build,form,example})=>{
 const guide=document.querySelector('main.paper'), ok=guide.dataset.edition===build&&guide.dataset.form===form;
 return {edition:ok,theme:document.documentElement.dataset.theme==='dark',fields:document.querySelectorAll('input,textarea,[contenteditable],select:not(#theme)').length,sections:guide.querySelectorAll('section.pf-block').length,blank:!Array.from(guide.querySelectorAll('dd')).some(x=>x.textContent.trim().length),exampleAsExpected:example?guide.querySelector('.pf-example')?.textContent.includes('Never fund')&&guide.querySelectorAll('.pf-addresses div').length===3:!guide.querySelector('.pf-example'),warning:guide.querySelector('.pf-warning').textContent.includes(form==='wallet-record'?'Print blank':'free of secrets')};
 },{build,form,example}));
 await p.locator('#theme').selectOption('contrast');
 row.theme&&=await p.evaluate(()=>document.documentElement.dataset.theme==='contrast');
 for(const [size,[width,height]] of Object.entries({screen320:[320,760],screen1280:[1280,840],...params})){
  const print=size in params;await p.setViewportSize({width,height});await p.emulateMedia({media:print?'print':'screen'});
  const check=await p.evaluate(({print,height})=>{
   const guide=document.querySelector('main.paper'), bound=guide.getBoundingClientRect(), cover=document.querySelector('.pf-screen'), content=Array.from(guide.querySelectorAll('h1,h2,aside,p,li,code,dt,dd,dt span:not(.pf-separator),.pf-head span,.pf-public,.pf-end'));
   const clipped=content.filter(el=>{
    let r=el.getBoundingClientRect(),css=getComputedStyle(el);
    if(!r.width||!r.height||r.left<bound.left-1||r.right>bound.right+1||r.bottom>bound.bottom+1||css.visibility!=='visible'||css.opacity==='0')return true;
    return el.clientWidth>0&&el.scrollWidth-el.clientWidth>1;
   });
   const normalize=t=>t.replace(/[\s·]/g,'').toLowerCase();
   const textSame=normalize(guide.innerText)===normalize(guide.textContent);
   const ui=!!cover.getClientRects().length!==print&&!!document.getElementById('theme').getClientRects().length!==print;
   const fits=document.documentElement.scrollWidth<=innerWidth+1&&(!print||bound.bottom<=height+1);
   return {ok:!clipped.length&&ui&&fits&&textSame,...(print?{height:Math.ceil(bound.bottom)}:{}),...(!(ui&&fits&&textSame&&!clipped.length)?{clipped:clipped.length,ui,fits,textSame}:{})};
  },{print,height});
  row[size]=print||!check.ok?check:check.ok;
 }
 }catch(e){row.error=e.name}finally{await ctx.close()}
}
}finally{await browser.close();fs.writeFileSync(path.join(__dirname,'checks.json'),JSON.stringify(results,null,2)+'\n');console.log(JSON.stringify(results));}
})().catch(e=>{console.log(e.name);process.exitCode=1});
