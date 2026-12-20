const pw=require('playwright'),path=require('node:path'),url=require('node:url')
module.exports=async(f,platform='chromium')=>{
const b=await pw[platform].launch({headless:true})
const ctx=await b.newContext({offline:true,permissions:[],acceptDownloads:false,serviceWorkers:'block',reducedMotion:'reduce'})
const root=url.pathToFileURL(path.resolve('targets')).href+'/'
let totals={engine:platform,version:b.version(),exceptions:0,nonlocal:0,ws:0}
await ctx.route('**/*',r=>{if(r.request().url().startsWith(root)) return r.continue(); totals.nonlocal++;return r.abort()})
let p = await ctx.newPage(); p.setDefaultTimeout(14000)
p.on('pageerror',()=>totals.exceptions++)
p.on('websocket',()=>totals.ws++)
async function go(s){await p.goto(root+s);await p.waitForFunction(()=>document.body.innerText.length>150)}
async function dump(){console.log((await p.locator('body').innerText()).slice(0,3200),await p.locator('input:visible,textarea:visible,button:visible,select:visible').evaluateAll(ls=>ls.map(e=>[e.tagName,e.getAttribute('aria-label')||e.innerText||e.placeholder,e.id,e.disabled].join(' '))))}
try{await f({p,dump,go,totals})}finally{await b.close()}}
