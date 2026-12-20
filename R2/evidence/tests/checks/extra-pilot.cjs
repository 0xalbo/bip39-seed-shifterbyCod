'use strict';
// Public Watch only rendering, guide references, signed input and navigation.
const pw=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{spawnSync}=require('child_process');
const [root,engine,dest]=process.argv.slice(2);
const report={engine,rows:[],errors:0,downloads:0,external:0,sockets:0};
const save=()=>fs.writeFileSync(dest,JSON.stringify(report,null,1)+'\n');
const verify=(mode,data)=>spawnSync(process.env.OFFLINE_PYTHON,['-I','-B',path.join(__dirname,'public.py')],{input:JSON.stringify([mode,data]),encoding:'utf8'}).stdout.trim()==='OK';
(async()=>{
 const b=await pw[engine].launch();report.version=b.version();
 try{
 for(let ed of ['B2','B3','B4']){
  const c=await b.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false});
  const base=pathToFileURL(path.resolve(root,ed,'release')).href+'/';
  await c.route('**/*',r=>r.request().url().startsWith(base)?r.continue():(report.external++,r.abort()));
  await c.routeWebSocket('**/*',s=>{report.sockets++;s.close()});
  await c.addInitScript(()=>{
   const blob=URL.createObjectURL;
   URL.createObjectURL=function(obj){if(obj.type==='text/csv')window.csvBody=obj.text();return blob.call(URL,obj)};
   HTMLAnchorElement.prototype.click=function(){if(this.download==='public-addresses.csv')window.saveSeen=true};
  });
  const p=await c.newPage();p.setDefaultTimeout(18000);
  p.on('pageerror',()=>report.errors++);p.on('download',d=>{report.downloads++;d.cancel()});
  const btn=name=>p.getByRole('button',{name,exact:true}),q=s=>p.locator(s);
  for(const pg of ['recovery-card','watch-only','workbench','expert']){
   let stage='startup';
   const r={ed,pg,checks:{}};report.rows.push(r);const ok=(key,v)=>{r.checks[key]=!!v};
   try{
    await p.goto(base+pg+'.html');
    if(pg==='recovery-card'){
      const data=await q('.pf-addresses div').evaluateAll(es=>es.map(e=>Array.from(e.querySelectorAll('code'),c=>c.textContent)));
      ok('printed',ed==='B2'?!data.length:verify('card',data));continue
    }
    if(pg==='watch-only'){
     stage='public example';await btn('Load public BIP84 example').click();await p.selectOption('#count','2');await p.click('#derive');
     await q('.address').first().waitFor();
     const rows=await q('.address').evaluateAll(es=>es.map(e=>[e.querySelector('code').textContent,e.querySelector('strong').textContent,e.querySelector('details code').textContent]));
     stage='public CSV';
     await btn('Save public CSV').evaluate(e=>{const d=e.closest('details');if(d)d.open=true;e.click()});
     ok('CSV',rows.length===2&&await p.evaluate(async rows=>window.saveSeen&&(await window.csvBody).split(/\r?\n/).join('|')===['path,address,public_key',...rows.map(x=>x.join(','))].join('|'),rows));
     for(const name of ['Address QR','Show public key QR','Show descriptor QR']){
      stage=name;
      const el=q('button').filter({hasText:name}).first();
      if(!await el.count()){r[name]='absent on example';continue}
      const data=await el.evaluate(e=>{for(let n=e;n;n=n.parentNode)if(n.tagName==='DETAILS')n.open=true;return e.previousElementSibling?.textContent});
      await el.click();await q('dialog canvas').waitFor();
      const png=await q('dialog canvas').evaluate(e=>e.toDataURL().split(',')[1]);
      ok(name,verify('qr',[png,name==='Address QR'?rows[0][1]:data]));
      await p.keyboard.press('Escape');await q('dialog[open]').waitFor({state:'hidden'});
     }
     await p.fill('#index','1');ok('exportsInvalidated',!await btn('Save public CSV').count()&&!await q('.address').count());continue
    }
    stage='ruler';await p.click('#legacy');
    const inp=q('.lg-step input');
    await inp.fill('-10');ok('hyphen',await inp.evaluate(e=>{e.select();return e.value.slice(e.selectionStart,e.selectionEnd)==='-10'}));
    const ruler=q('.lg-ruler');await ruler.scrollIntoViewIfNeeded();const rc=await ruler.boundingBox();
    const x=rc.x+rc.width/2,y=rc.y+rc.height/2;
    await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x+36,y,{steps:3});await p.mouse.up();
    ok('drag',Number(await inp.inputValue())===-13);
    for(let d of [0,2048,-2048,1e12,-1e12,1,-1]){
     await inp.fill(String(d));ok('identity_'+d,/identity shift/i.test(await q('#legacy-direction').innerText())===(d%2048===0));
    }
    stage='mode';await p.click('#session');await p.click('#enter');ok('consent',await p.isVisible('#agree'));
    const cancel=q('main button').filter({hasText:/Back|home/i}).first();
    if(await cancel.isVisible())await cancel.click();else if(await p.locator('main .back').isVisible())await p.locator('main .back').click();else await p.goBack();
    ok('gateExited',!await p.isVisible('#agree')&&!(await q('#legacy-output > *').count()));
    stage='unknown';await p.goto(base+pg+'.html#not-a-view');await p.reload();
    ok('unknown',await p.isVisible('#restore'));
   }catch(e){r.stop={stage,type:e.name,line:e.stack?.match(/extra.cjs:(\d+)/)?.[1]}}
   finally{save()}
  }
  await c.close();
 }
 }finally{await b.close();save()}
})().catch(e=>{console.error(e.name);process.exitCode=1})
