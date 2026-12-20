'use strict';
const pw=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict');
const path=require('node:path'),{pathToFileURL}=require('node:url'),{createHash}=require('node:crypto');
const [folder,tag,engine,mode,output]=process.argv.slice(2);
assert(folder&&['R2','R3'].includes(tag)&&['chromium','webkit','firefox'].includes(engine)&&['launch','matrix','forced','sample','density','focus','motion','startup'].includes(mode)&&!fs.existsSync(output));
const pages=['index.html',...['B2','B3','B4'].flatMap(ed=>[ed+'/index.html',...['expert','workbench','watch-only','wallet-record','recovery-card'].map(form=>ed+'/release/'+form+'.html')])];
const dir=path.resolve(folder);
const results={engine,mode,tag,unexpected:0,errors:0,dialogs:0,sockets:0,failures:[],rows:[]};
const sha=s=>createHash('sha256').update(s).digest('hex');
results.hashes=Object.fromEntries(pages.map(p=>[p,sha(fs.readFileSync(path.join(dir,p)))]));
const themes=['auto','light','classic','dark','contrast'],widths=[320,360,768,1280,1600];
function install(){
  function visible(e){
    if(!e || e.closest('[hidden],[inert],dialog:not([open])'))return false;
    if(!e.getClientRects().length || !e.offsetWidth||!e.offsetHeight)return false;
    if(e.checkVisibility && !e.checkVisibility({visibilityProperty:true,opacityProperty:true,contentVisibilityAuto:true}))return false;
    for(let n=e;n;n=n.parentElement){
      const c=getComputedStyle(n);
      if(c.display==='none'||c.visibility!=='visible'||!Number(c.opacity))return false;
      if(n.localName==='details'&&!n.open && n!==e && !n.querySelector(':scope>summary')?.contains(e))return false;
    }
    return true;
  }
  const mark=e=>(e.tagName.toLowerCase()+(e.id&&/^[-a-zA-Z]{1,22}$/.test(e.id)?'#'+e.id:'')+(typeof e.className==='string'&&/^[a-zA-Z -]{1,48}$/.test(e.className)?'.'+e.className.replaceAll(' ','.'):''));
  function rgb(s) {
    if(!/^rgba?\(/.test(s))return null;
    const a=s.match(/[\d.]+/g).map(Number);
    return a.length===4?a:[...a,1];
  }
  function mix(a,b){
    if(!a||!b)return null;
    return a.slice(0,3).map((x,k)=>x*a[3]+b[k]*(1-a[3])).concat(1);
  }
  function bg(e) {
    if(!e)return [255,255,255,1];
    const c=getComputedStyle(e);
    if(c.backgroundImage!=='none'||Number(c.opacity)!==1||c.filter!=='none')return null;
    const a=rgb(c.backgroundColor);
    return !a||a[3]===1?a:mix(a,bg(e.parentElement));
  }
  const lum=a=>a.slice(0,3).reduce((s,v,k)=>{
    const x=v/255;return s+[.2126,.7152,.0722][k]*(x<=.04045?x/12.92:((x+.055)/1.055)**2.4);
  },0);
  const contrast=(a,b)=>(Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
  const round=x=>Math.round(x*1000)/1000;
  const controls='a[href],button,textarea,select,input,summary,[tabindex]';
  const name=e=>!!(e.getAttribute('aria-label')?.trim()||e.getAttribute('aria-labelledby')?.split(/\s+/).some(x=>document.getElementById(x)?.textContent.trim())||
    e.labels?.length&&Array.from(e.labels).some(l=>l.textContent.trim()) || !/^(input|textarea|select)$/.test(e.localName)&&e.innerText?.trim()||e.title);
  const inBounds=e=>{const r=e.getBoundingClientRect();return r.left>=-1&&r.right<=document.documentElement.clientWidth+1};
  window.auditPage=(tag)=>{
    const modal=document.querySelector('dialog[open]'),scope=modal||document.body;
    const out={modal:!!modal,width:innerWidth,dx:document.documentElement.scrollWidth-document.documentElement.clientWidth,
      theme:document.querySelector('#theme')?.value||'',controls:0,bounds:[],unlabelled:[],fields:0,borderFlags:[],marker:false,
      tests:0,skipped:0,minText:22,minLarge:22,flags:[],activeTransitions:document.getAnimations().filter(a=>a.transitionProperty).length};
    out.marker=[...document.querySelectorAll('.version,.pf-edition,.label.cap')].some(e=>visible(e)&&e.innerText.includes(tag)&&inBounds(e));
    for(const e of Array.from(scope.querySelectorAll(controls)).filter(visible)){
      out.controls++;
      if(!inBounds(e))out.bounds.push(mark(e));
      if(!name(e)&&e.tabIndex>=0)out.unlabelled.push(mark(e));
      if(e.disabled || !e.matches('input:not([type=radio],[type=checkbox]),textarea,select'))continue;
      const c=getComputedStyle(e),b=bg(e.parentElement),a=bg(e),border=rgb(c.borderTopColor);
      if(!b||!border||!a||parseFloat(c.borderTopWidth)<1)continue;
      out.fields++;
      const ratio=Math.max(contrast(mix(border,a),b),contrast(a,b));
      if(ratio<3)out.borderFlags.push([mark(e),round(ratio)]);
    }
    const walker=document.createTreeWalker(scope,NodeFilter.SHOW_TEXT),visited=new Set();
    for(let n=walker.nextNode();n;n=walker.nextNode()){
      if(!n.nodeValue.trim())continue;
      const e=n.parentElement;
      if(!e||visited.has(e)||e.closest('script,style,noscript,svg,select,template,[disabled],button:disabled')||!visible(e))continue;
      const r=document.createRange();r.selectNodeContents(n);
      const rect=r.getBoundingClientRect();
      if(!rect.width||!rect.height)continue;
      visited.add(e);
      const c=getComputedStyle(e),background=bg(e),f=rgb(c.color),fg=mix(f,background);
      if(!background||!fg||f[3]===0){out.skipped++;continue}
      const x=contrast(fg,background);
      const large=parseFloat(c.fontSize)>=(+c.fontWeight>=700?18.66666:24);
      const key=large?'minLarge':'minText';
      out[key]=Math.min(x,out[key]);out.tests++;
      if(x<(large?3:4.5))out.flags.push([mark(e),round(x),large?'large':'normal']);
    }
    out.minLarge=out.minLarge===22?null:round(out.minLarge);
    out.minText=out.minText===22?null:round(out.minText);
    return out;
  };
  window.auditFocus=()=>{
    const e=document.activeElement;
    if(!e||e===document.body)return {name:'body'};
    const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,hit=document.elementFromPoint(x,y);
    const c=getComputedStyle(e),color=rgb(c.outlineColor),base=bg(parseFloat(c.outlineOffset)<0?e:e.parentElement);
    const outline=c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>0;
    return {name:mark(e),visible:visible(e),named:name(e),anyHit:[r.top+3,r.bottom-3,y].some(h=>{
        const t=document.elementFromPoint(x,h);return t&&e.contains(t);
      }),hit:!!hit&&(e===hit||e.contains(hit)),outline,
      focusVisible:e.matches(':focus-visible'),outlineContrast:outline&&color&&base?round(contrast(mix(color,base),base)):null};
  };
}
async function frame(p){await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))}
const save=()=>fs.writeFileSync(output,JSON.stringify(results)+'\n');
async function launch(b,dpr=1){
 const c=await b.newContext({offline:engine!=='webkit',serviceWorkers:'block',permissions:[],acceptDownloads:false,colorScheme:'dark',deviceScaleFactor:dpr,forcedColors:mode==='forced'?'active':'none'});
 const urls=new Set(pages.map(s=>pathToFileURL(path.join(dir,s)).href));
 await c.route('**/*',r=>urls.has(r.request().url().split(/[?#]/)[0])?r.continue():(results.unexpected++,r.abort()));
 await c.routeWebSocket('**/*',r=>{results.sockets++;r.close()});
 await c.addInitScript(()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(new Error('Mock denial')),readText:()=>Promise.reject(new Error('Mock denial'))}})});
 await c.addInitScript(install);
 const p=await c.newPage();p.setDefaultTimeout(6000);
 p.on('pageerror',()=>results.errors++);
 p.on('dialog',d=>{results.dialogs++;d.dismiss()});
 p.on('download',d=>{results.unexpected++;d.cancel()});
 const scan=()=>p.evaluate(t=>window.auditPage(t),tag);
 const viewport=w=>p.setViewportSize({width:w,height:w<500?640:900});
 const go=async file=>{
   await p.goto(pathToFileURL(path.join(dir,file)).href+'?theme=light');
   await p.waitForFunction(()=>!!document.querySelector('#theme')&&document.body.innerText.length>120);
   await frame(p);
 };
 const switchTheme=theme=>p.evaluate(t=>{
   const e=document.querySelector('#theme');e.value=t;e.dispatchEvent(new Event('change',{bubbles:true}));
 },theme);
 const setup=async(file,state)=>{
   if(state==='default')return;
   if(state==='long'||state==='invalid'){
     if(file.includes('watch-only')){
       await p.getByRole('button',{name:'Load public BIP84 example',exact:true}).click();
       if(state==='invalid')await p.fill('#xpub','test-only');
       if(await p.isEnabled('#derive'))await p.click('#derive');
     }else{
       await p.click('#restore');await p.check('#empty');
       if(state==='invalid')await p.fill('#words','test-only');
       if(await p.isEnabled('#derive'))await p.click('#derive');
     }
     if(state==='long')await p.waitForSelector('.address');
     else await p.waitForFunction(()=> {
       const e=document.getElementById('word-status')||document.querySelector('.fault');
       return !document.querySelector('.address')&&!!(e?.offsetWidth&&e?.textContent);
     });
   }
   if(state==='hide')await p.click('#hide');
   if(state==='expanded'){
     await p.evaluate(()=>{for(const e of document.querySelectorAll('details'))e.open=true});
   }
   await frame(p);
 };
 let phase='';
 for(const file of pages){
  if(['launch','motion'].includes(mode)&&!file.includes('index.html'))continue;
  if(mode==='startup'&&!['index.html','B2/index.html','B2/release/workbench.html','B2/release/watch-only.html','B2/release/recovery-card.html'].includes(file))continue;
  const key=/expert|workbench|watch-only/.test(file);
  const states=mode==='sample'?(key?['long','invalid','hide']:file==='index.html'?['expanded']:[]):['default'];
  for(const state of states){
   try{
    phase='load';await viewport(320);await go(file);phase='setup';await setup(file,state);
    const widthsUsed=mode==='matrix'?widths:mode==='focus'?[320,1280]:['startup','sample'].includes(mode)?[320,768,1280]:[320,1280];
    for(const width of widthsUsed){
     phase='size';await viewport(width);
     if(mode==='focus'){
       phase='focus';
       await go(file);
       const row={file,width,state,stops:[]};
       for(let i=0;i<16;i++){
         await p.keyboard.press(i<10?'Tab':'Shift+Tab');await frame(p);
         row.stops.push(await p.evaluate(()=>window.auditFocus()));
       }
       results.rows.push(row);continue;
     }
     for(const theme of mode==='density'?['light']:mode==='forced'?['auto','contrast']:themes){
       phase='theme';
       await switchTheme(theme);
       const start=Date.now(),initial=await scan();
       const row={file,state,width,dpr,theme,initial};
       results.rows.push(row);
       if(mode==='motion'){
         row.motion=[];
         for(const interval of [100,370,1000,2250]){
           await p.waitForTimeout(Math.max(0,interval-(Date.now()-start)));
           row.motion.push({ms:Date.now()-start,...await scan()});
         }
       }else{
         await frame(p);
         if(mode==='startup')await p.waitForTimeout(205);
         row.settled={ms:Date.now()-start,...await scan()};
       }
       if(mode==='density'||mode==='forced')row.env=await p.evaluate(()=>({density:devicePixelRatio,forced:matchMedia('(forced-colors:active)').matches}));
     }
    }
   }catch(e){results.failures.push({file,state,phase,type:e.name,line:Number(/presentation.cjs:(\d+)/.exec(e.stack)?.[1])||0});}
   save();
  }
 }
 await c.close();
}
(async()=>{const b=await pw[engine].launch({headless:true});results.version=b.version();try{
 for(const dpr of mode==='density'?[1.25,1.5,1.75,2]:[1])await launch(b,dpr)
}finally{await b.close();save()}
console.log(engine,mode,results.rows.length,'driver',results.failures.length,'events',results.unexpected,results.errors,results.sockets,results.dialogs);
})().catch(e=>{save();console.error(e.name);process.exitCode=1})
