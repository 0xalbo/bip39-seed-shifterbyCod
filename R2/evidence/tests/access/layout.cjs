const {root,pages,engine,run,visit,stop,settle,inspect,status,ax,lineno}=require('./shared.cjs');
const sizes=[[320,640],[360,640],[768,900],[1280,900],[1600,960]];
const themes=['auto','light','classic','dark','contrast'];
async function measure(p){
 const stats=await inspect(p);
 return {ok:status(stats),...stats};
}
async function contrast(p){
 return p.evaluate(()=>{
  const css=getComputedStyle(document.documentElement),ctx=document.createElement('canvas').getContext('2d');
  const lum=n=>{
   ctx.fillStyle='#120001';ctx.fillStyle=css.getPropertyValue('--'+n).trim();const raw=ctx.fillStyle;
   if(raw==='#120001')throw Error('missing');
   return raw.slice(1).match(/../g).map(x=>parseInt(x,16)/255).map(x=>x<=0.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((v,x,i)=>v+x*[.2126,.7152,.0722][i],0);
  };
  const ratio=(a,b)=>+((Math.max(a,b)+.05)/(Math.min(a,b)+.05)).toFixed(2);
  return ['ink/paper','ink/surface','muted/paper','muted/surface','accent/paper','risk/gold','onbutton/button','edge/paper'].map(v=>ratio(...v.split('/').map(lum)));
 })
}
run(async({setup,result})=>{
 result.sizes=sizes;result.themes=themes;result.ratios=['ink/paper','ink/surface','muted/paper','muted/surface','accent/paper','risk/gold','onbutton/button','edge/paper'];result.zoomMode='Scaled viewport and device density, emulation only. Browser zoom and OS scaling remain native work.';
 let p=await setup();
 for(const s of pages){
  const row={s,dimensions:[],keys:[],tokens:{},zoom:[]};result.rows.push(row);let stage='launch';
  try{
   await visit(p,root+s);stage='names';row.ax=await ax(p);
   for(const [width,height] of sizes){
    stage='viewport-'+width;await p.setViewportSize({width,height});
    for(const theme of themes){
     stage='theme-'+theme;await p.locator('#theme').selectOption(theme);await settle(p);
     const obs=await measure(p);
     row.dimensions.push({width,theme,match:await p.evaluate(t=>(document.documentElement.dataset.theme||'auto')===t,theme),...obs});
     if(width===320&&theme!=='auto')row.tokens[theme]=await contrast(p)
    }
    stage='keyboard';await visit(p,root+s+'?theme=contrast');
    const keys={width,forward:0,reverse:0,issues:[]};
    for(const [direction,key,count] of [['forward','Tab',24],['reverse','Shift+Tab',8]]){
     for(let i=0;i<count;i++){
      await p.keyboard.press(key);
      let pt=await stop(p);
      if(pt?.covered){
       // WebKit can start scrolling asynchronously on focus. Preserve both samples.
       (keys.immediate||=[]).push({direction,i,...pt});
       await p.waitForTimeout(500);pt=await stop(p);
      }
      if(!pt){if(i>0)break;continue}
      keys[direction]++;
      if(pt.hidden||pt.covered||pt.outside||!pt.outline)keys.issues.push({direction,i,...pt});
     }
    }
    row.keys.push(keys)
   }
  }catch(e){result.interrupted.push({s,stage,type:e.name,line:lineno(e)})}
 }
 await p.context().close();
 for(const ratio of [1,1.25,1.5,2]){
  p=await setup({viewport:{width:Math.round(1280/ratio),height:Math.round(900/ratio)},deviceScaleFactor:ratio});
  try{
   for(const row of result.rows){
    await visit(p,root+row.s+'?theme=light');
    row.zoom.push({ratio,measured:await p.evaluate(()=>devicePixelRatio),...await measure(p)});
   }
  }finally{await p.context().close()}
 }
});
