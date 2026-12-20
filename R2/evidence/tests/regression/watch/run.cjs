const chromium=require('playwright')[process.env.ENGINE||'chromium'],{execFileSync}=require('node:child_process'),path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs');
async function check(browser,build,edition){
 const uri=pathToFileURL(path.resolve(__dirname,'../targets',build,edition,'release/watch-only.html')).href;
 const context=await browser.newContext({offline:true,permissions:[],serviceWorkers:'block',acceptDownloads:false});
 const s={build,edition,version:browser.version(),network:0,sockets:0,exceptions:0,checks:{},rowsCompared:0},ok=s.checks;
 let phase='start';
 await context.route('**/*',r=>{if(r.request().url()===uri)return r.continue();s.network++;return r.abort()});
 await context.routeWebSocket('**/*',r=>{s.sockets++;r.close()});
 const p=await context.newPage();p.on('pageerror',()=>s.exceptions++);p.setDefaultTimeout(14000);
 try{
 await p.goto(uri);
 const loc=k=>p.locator('#'+k),click=id=>loc(id).click(),text=t=>p.getByRole('button',{name:t}).click(),fill=(id,v)=>loc(id).fill(v),sel=(id,v)=>loc(id).selectOption(String(v)),rows=p.locator('.address'),alert=p.locator('[role=alert]');
 const clean=async()=>!await rows.count()&&!await alert.count();
 ok.blankStart=await loc('xpub').inputValue()===''&&await clean();
 await text('Load public BIP84 example');
 const sample=await loc('xpub').inputValue();
 phase='reference';
 const ref=JSON.parse(execFileSync(process.env.OFFLINE_PYTHON,[path.join(__dirname,'compare.py')],{input:sample,stdio:['pipe','pipe','ignore']}));
 s.embit=ref.version;
 async function compare(label,n,b=0,start=0,descriptor=false,action=()=>click('derive')){
    phase=label;await action();await p.locator('.address,[role=alert]').first().waitFor();
    const got=await rows.evaluateAll(rs=>rs.map(x=>[x.querySelector('strong').textContent,x.querySelector('details code').textContent,x.querySelector('code').textContent]));
    s.rowsCompared+=got.length;
    ok[label]=got.length===n&&got.every(([addr,pk,where],j)=>{
     const index=start+j,[expected,key]=index===2147483647?ref.last:ref.rows[b][index];
     return addr===expected&&pk===key&&where===(descriptor?"m/84'/0'/0'":'account')+'/'+b+'/'+index;
    });
 }
 async function invalid(label,id,val,restore,select=false){
   phase=label;
   const set=select?sel:fill;await set(id,val); const before=await clean();
   await click('derive');await p.locator('.address,[role=alert]').first().waitFor();
   ok[label]=before&&!await rows.count()&&await alert.isVisible()&&!/worker failed|timed out/i.test(await alert.textContent());
   await set(id,restore);ok[label]&&=await clean();
 }
 await compare('default5',5);
 for(const n of [1,2,10,20]){await sel('count',n);ok['countResets'+n]=await clean();await compare('count'+n,n)}
 await compare('next20',20,0,20,false,()=>text('Next page'));
 await compare('prev20',20,0,0,false,()=>text('Previous page'));
 await sel('change',1);ok.branchResets=await clean();await compare('change20',20,1);
 await sel('change',0);await sel('count',1);await fill('index','2147483647');await compare('last',1,0,2147483647);
 await invalid('rangeOverflow','count',2,1,true);await fill('index','0');
 for(const [k,v] of [['overMax','2147483648'],['negative','-1'],['leadingZero','01'],['decimal','1.5'],['empty','']])await invalid(k,'index',v,'0');
 await invalid('networkMismatch','network','testnet','mainnet',true);await invalid('accountMismatch','account','1','0');
 await invalid('emptyKey','xpub','',sample);await invalid('badKeyChecksum','xpub',sample.slice(0,-1)+(sample.endsWith('A')?'B':'A'),sample);
 await fill('xpub',ref.zpub);await compare('zpub',1);await invalid('wrongScript','script',49,84,true);
 await fill('xpub',ref.desc[0]);await compare('descriptor',1,0,0,true);
 await invalid('wrongBranch','change',1,0,true);await invalid('noChecksum','xpub',ref.desc[0].split('#')[0],ref.desc[0]);
 await invalid('badDescriptorChecksum','xpub',ref.desc[0].slice(0,-1)+'!',ref.desc[0]);
 await text('Load public BIP84 example'); await sel('count',20);
 phase='race';await p.evaluate(()=>{document.getElementById('derive').click();let e=document.getElementById('index');e.value='3';e.dispatchEvent(new Event('input',{bubbles:true}))});
 await p.waitForTimeout(400);ok.staleSuppressed=await clean()&&!await p.getByText('Calculating locally',{exact:false}).count();
 await compare('afterEdit',20,0,3);
 phase='clear';await click('clear');
 ok.clear=await clean()&&await loc('xpub').inputValue()===''&&await loc('index').inputValue()==='0'&&await loc('count').inputValue()==='5'&&!await p.evaluate(k=>document.body.textContent.includes(k),sample);
 }catch(e){s.error=e.name;s.phase=phase;}
 finally{await context.close();fs.writeFileSync(path.join(__dirname,build+'-'+edition+'.json'),JSON.stringify(s,null,2)+'\n');console.log(build,edition,s.phase,s.error,s.rowsCompared,Object.keys(ok).length,Object.keys(ok).filter(k=>!ok[k]),s.network,s.sockets,s.exceptions)}
}
(async()=>{const browser=await chromium.launch({headless:true});try{for(const b of ['Flexible-Dice'])await Promise.all(['B2','B3','B4'].map(e=>check(browser,b,e)))}finally{await browser.close()}})().catch(e=>{console.error(e.name);process.exitCode=1});
