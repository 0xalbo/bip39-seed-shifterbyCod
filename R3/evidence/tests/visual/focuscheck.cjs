const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({headless:true}),c=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,colorScheme:'dark'});
await c.route('**/*',r=>r.request().url().startsWith('file:///')?r.continue():r.abort());
const p=await c.newPage();
for(const w of [320,1280]){
 await p.setViewportSize({width:w,height:w===320?640:900});await p.goto('file://'+process.argv[2]+'/B2/release/watch-only.html?theme=light');
 for(const i of Array(16).keys()){
 await p.keyboard.press(i<10?'Tab':'Shift+Tab');await p.waitForTimeout(60);
 const info=()=>p.evaluate(()=>{const e=document.activeElement,r=e.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return [e.id||e.tagName,Math.round(r.top),Math.round(r.bottom),Math.round(scrollY),hit?.id||hit?.tagName,Math.round(document.querySelector('header').getBoundingClientRect().bottom)]});
 const m=await info();
 if(m[0]==='xpub'){await p.waitForTimeout(510);console.log(w,i,m,await info())}
 }
}
await b.close()})();
