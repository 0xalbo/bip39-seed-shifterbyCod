import {createRequire} from 'module';import fs from 'fs';import path from 'path';import {pathToFileURL} from 'url';
const require=createRequire(import.meta.url);export const {chromium}=require('playwright');
export const ROOT=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..');
export const PKG=process.env.PKG||ROOT+'/unzipped';const Z=fs.readdirSync(PKG);
export const DIR={B2:Z.find(x=>/^Seed-Shifter-B2/.test(x)),B3:Z.find(x=>/^Seed-Shifter-B3/.test(x)),B4:Z.find(x=>/B4/.test(x)&&!/All|Coll/.test(x))};
export const file=(ed,page)=>`${PKG}/${DIR[ed]}/release/${page}.html`;
export const url=(ed,page)=>pathToFileURL(file(ed,page)).href;
export async function open(ed,page,opt={}){
  const browser=opt.browser||await chromium.launch({args:opt.args||[]});
  const ctx=await browser.newContext({viewport:{width:1280,height:900},...(opt.ctx||{})});
  const log={console:[],requests:[],errors:[]};
  const p=await ctx.newPage();
  // The new build asks before it erases a backup or rolls. These older tests want to leave, so they answer Leave.
  const click=p.click.bind(p);p.click=async(s,...a)=>{const r=await click(s,...a);if(!p.stay&&/brand|#clear|#slip-switch|#slip-again|#slip-open|#session|#rehearse/.test(s)&&await p.locator('#leave-yes').count()){p.asked=(p.asked||0)+1;await click('#leave-yes');}return r;};
  p.on('console',m=>{if(['error','warning'].includes(m.type()))log.console.push(m.type()+': '+m.text())});
  p.on('pageerror',e=>log.errors.push(String(e)));
  ctx.on('request',r=>{log.requests.push(r.url().slice(0,120))});
  if(opt.init)await p.addInitScript(opt.init,opt.arg);
  await p.goto(opt.url||url(ed,page)+(opt.hash||''));
  return {browser,ctx,p,log};
}
export async function priv(p){ // start an empty private session
  await p.click('#session');await p.check('#agree');await p.click('#enter');
}
// Wallet Lab asks for a confirmation first. Older builds open at once.
export const lab=async p=>{await p.click('#walletLab');if(await p.locator('#lab-agree').count()){await p.check('#lab-agree');await p.click('#lab-open');}};
export const text=async(p,s='main')=>(await p.locator(s).innerText()).replace(/\n{2,}/g,'\n');
export const save=(n,o)=>{fs.mkdirSync(path.dirname(`${ROOT}/evidence/${n}`),{recursive:true});fs.writeFileSync(`${ROOT}/evidence/${n}`,typeof o==='string'?o:JSON.stringify(o,null,1))};
// choose a value the way a user does: visible radio card when the select is replaced, otherwise the select
export async function pick(p,id,v){const r=p.locator(`main input[name="choice-${id}"][value="${v}"]`);if(await r.count()&&await r.first().evaluate(x=>!!x.offsetParent||!!x.closest('label')?.offsetParent)){await r.first().check({force:true,timeout:4000});}else await p.selectOption('#'+id,v,{timeout:4000});}
export const ids=async p=>'IDS '+await p.$$eval('main [id]',b=>b.filter(x=>x.offsetParent).map(x=>x.tagName[0]+':'+x.id+(x.type?'('+x.type+')':'')).join(' '));
