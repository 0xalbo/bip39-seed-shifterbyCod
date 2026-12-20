const {run,root,areas,visit}=require('./shared.cjs');
const {pathToFileURL,fileURLToPath}=require('node:url'),path=require('node:path');
run(async({setup,result})=>{
 for(const id of areas)for(const mode of ['combined','standalone']){
  const origin=mode==='combined'?root+id+'/':pathToFileURL(path.join(path.dirname(fileURLToPath(root)),id)).href+'/';
  const p=await setup({},[origin]);const row={s:id,mode,signals:[]};result.rows.push(row);
  p.on('request',r=>{if(r.url().startsWith(origin))return;row.signals.push({protocol:new URL(r.url()).protocol,type:r.resourceType(),localObject:/^blob:(null|file:\/\/)?\/[0-9a-f-]{36}$/i.test(r.url())})});
  await visit(p,origin+'release/watch-only.html?theme=classic');
  await p.getByRole('button',{name:'Load public BIP84 example'}).click();await p.locator('#derive').click();
  await p.locator('.address,.fault').first().waitFor({timeout:6000}).catch(()=>{});
  row.failed=await p.locator('.fault').isVisible();row.derived=await p.locator('.address').count();
  await p.context().close();
 }
})
