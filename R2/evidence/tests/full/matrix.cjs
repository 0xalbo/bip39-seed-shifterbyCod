'use strict';
// R2 developer exercise. Use an isolated, offline host and a clean local
// extraction. Never provide real data. No clipboard or hardware operations.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {spawn}=require('node:child_process'),readline=require('node:readline');
const playwright=require('playwright');
const app=process.argv[2],dest=process.argv[3],mode=process.argv[4],engine=process.env.ENGINE||'chromium';
if(!app||!dest||!dest.endsWith('.json')||fs.existsSync(dest)||!['qr','make'].includes(mode))throw Error('Use extraction, new report.json and qr or make');
const pipe=spawn(process.env.OFFLINE_PYTHON||'python3',['-I','-B',path.join(__dirname,'oracle.py'),'--test-pipe'],{stdio:['pipe','pipe','ignore']});
const pending=[];
readline.createInterface({input:pipe.stdout}).on('line',line=>pending.shift()(JSON.parse(line)));
const ask=async obj=>{
  const ans=await new Promise(resolve=>{pending.push(resolve);pipe.stdin.write(JSON.stringify(obj)+'\n')});
  if(ans.failed)throw Error('reference');
  return ans;
};
const results={mode,engine,driver:process.env.DRIVER||'playwright',serial:!!process.env.SERIAL,rows:[]},lengths=[128,160,192,224,256];
const fmt=bits=>[128,256].includes(bits)?['words','standard','compact']:['words'];
async function run(){
  results.versions=await ask({op:'versions'});
  const vectors=await ask({op:'vectors'});
  const b=await playwright[engine].launch({headless:true,timeout:60000,executablePath:process.env.PROBE_BROWSER||undefined});
  results.browserVersion=b.version();
  async function exercise(ed,page){
    const source=path.resolve(app,ed,'release',page+'.html');
    const url=pathToFileURL(source).href;
    const row={ed,page,sha256:require('node:crypto').createHash('sha256').update(fs.readFileSync(source)).digest('hex'),checks:{},groups:[],events:{network:0,sockets:0,errors:0,popups:0,downloads:0,dialogs:0}};
    results.rows.push(row);
    const c=await b.newContext({offline:true,permissions:[],reducedMotion:'reduce',acceptDownloads:false,serviceWorkers:'block'});
    await c.route('**/*',r=>{
      if(r.request().url().split('#')[0]===url&&r.request().isNavigationRequest())return r.continue();
      row.events.network++;return r.abort();
    });
    await c.routeWebSocket(/.*/,s=>{row.events.sockets++;s.close()});
    const p=await c.newPage();p.setDefaultTimeout(30000);
    p.on('pageerror',()=>row.events.errors++);
    p.on('dialog',d=>{row.events.dialogs++;d.dismiss()});
    p.on('download',d=>{row.events.downloads++;d.cancel()});
    p.on('popup',other=>{row.events.popups++;other.close()});
    await p.goto(url);
    const dom=process.env.DRIVER==='dom',loc=s=>p.locator(s);
    // The DOM lane still checks visibility and disabled state. It never
    // unhides or enables controls. It avoids simultaneous browser key entry.
    async function action(s,type='click',v=null){
      return p.evaluate(([s,type,v])=>{
        const items=Array.from(document.querySelectorAll(s));
        if(items.length!==1)throw Error('unexpected target count');
        const el=items[0];
        if(el.matches(':disabled')||el.closest('[inert],[hidden]')||!el.getClientRects().length||getComputedStyle(el).visibility==='hidden')
          throw Error('control unavailable');
        if(type==='click')return el.click();
        if(type==='checked'){
          if(el.checked!==v)el.click();
          if(el.checked!==v)throw Error('checkbox did not change');
          return;
        }
        el.value=v;
        el.dispatchEvent(new Event('input',{bubbles:true}));
        el.dispatchEvent(new Event('change',{bubbles:true}));
        if(el.value!==v)throw Error('fixture mismatch');
      },[s,type,v]);
    }
    const button=name=>p.getByRole('button',{name,exact:true}),
      click=s=>dom?action(s):loc(s).click(),
      choose=(s,v)=>dom?action(s,'value',String(v)):loc(s).selectOption(String(v)),
      select=(s,v)=>dom?action(s,'value',v):loc(s).fill(v),
      tick=(s,flag=true)=>dom?action(s,'checked',flag):(flag?p.check(s):p.uncheck(s)),
      visible=s=>loc(s).isVisible(),options=s=>loc(s).evaluate(el=>Array.from(el.options,o=>o.value)),
      no=s=>loc(s).count().then(n=>n===0),wait=s=>loc(s).waitFor({state:'visible'});
    let stage='start';
    const check=(label,value)=>{
      const key=stage+'.'+label;
      if(key in row.checks)throw Error('duplicate');
      row.checks[key]=!!value;
      if(!value)throw Error('condition');
    };
    const qrCanvas=async()=>{await wait('#qr-modal canvas');return loc('#qr-modal canvas').evaluate(el=>el.toDataURL().split(',')[1])};
    const closeQR=async()=>{await p.keyboard.press('Escape');await loc('#qr-modal').waitFor({state:'detached'})};
    const importImage=async(type,bytes,mime='image/png',accept=true)=>{
      const before=await p.inputValue('#words');
      await button('Read QR code').click();
      await choose('#qr-modal select',type);
      await loc('#qr-modal input[type=file]').setInputFiles({name:mime==='image/png'?'sample.png':'sample.jpg',mimeType:mime,buffer:bytes});
      if(!accept){
        await p.waitForFunction(()=>document.querySelector('#qr-modal [role=status]')?.textContent.includes('Try manual entry'));
        const status=await loc('#qr-modal [role=status]').innerText();
        await closeQR();
        check('rejected',before===await p.inputValue('#words')&&!status.includes('time limit')&&!status.includes('unavailable'));
        check('limit',status.includes('2 MiB')===(bytes.length>2097152));
        return;
      }
      await wait('#qr-modal .warning,[id=qr-modal] p.warning');
      const replace=button(type==='compact'?'Use bytes as entropy and replace input':'Replace input with scanned words');
      await replace.waitFor();
      check('precommit',before===await p.inputValue('#words')&&await visible('#qr-modal .warning')&&await button('Inspect words').isVisible());
      await replace.click();await loc('#qr-modal').waitFor({state:'detached'});
    };
    const reset=async()=>{
      await click('#clear');await click('#restore');
      await select('#words','disposable test input');
    };
    const qr=async()=>{
      let controls,canonical;
      for(const bits of lengths){
        for(const type of fmt(bits)){
          stage='QR-01.'+bits+'.'+type;
          await click('#clear');await click('#restore');
          const words=vectors[bits];
          await select('#words',words);await tick('#empty');await choose('#network','testnet');
          if(await p.inputValue('#words')!==words)throw Error('fixture mismatch');
          await click('#derive');await loc('.address > strong').first().waitFor();
          check('concealed',await no('#phrase'));
          await click('#reveal');
          check('roundTrip',await loc('#phrase').textContent()===words);
          check('formats',String(await options('#format'))===String(fmt(bits)));
          await p.getByText('Expert view · full secret',{exact:true}).click();
          const numbering=loc('details[open]').filter({hasText:'Expert view'}).locator('select');
          await numbering.waitFor();
          for(const base of [1,0]){
            await numbering.selectOption(String(base));
            const display=await numbering.evaluate(el=>el.closest('details').querySelector('code').textContent.trim().split(/\s+/).map(Number));
            check('numbering'+base,await ask({op:'positions',words,bits,base,display}));
          }
          await p.getByText('Full-secret QR',{exact:true}).click();await choose('#format',type);
          await button('Open full-secret QR').click();
          check('warning',await visible('#qr-modal .warning')&&await no('#qr-modal canvas'));
          await button('Reveal full-secret QR').click();
          const png=await qrCanvas();
          const decoded=await ask({op:'decode',words,bits,type,png,controls:!controls});
          check('rawBytes',decoded.decoded);
          if(!controls){check('imageControls',decoded.controlsValid);controls=decoded.controls;canonical=words}
          await closeQR();
          check('remasked',await no('#phrase,canvas'));
          await reset();
          await importImage(type,Buffer.from(png,'base64'));
          check('reimport',await p.inputValue('#words')===words);
          row.groups.push(stage);
        }
      }
      stage='QR-01.cancel';
      await reset();const before=await p.inputValue('#words');await button('Read QR code').click();await closeQR();
      check('unchanged',await p.inputValue('#words')===before);
      for(const [key,data] of [['invalid',Buffer.from('invalid')],['exactLimit',Buffer.alloc(2097152)],['oversize',Buffer.alloc(2097153)],...Object.entries(controls).map(([k,v])=>[k,Buffer.from(v,'base64')])]){
        stage='QR-01.image.'+key;
        const accept=key==='2048x1024'||key==='jpeg';
        await importImage('words',data,['jpeg','metadata'].includes(key)?'image/jpeg':'image/png',accept);
        if(accept){check('matches',await p.inputValue('#words')===canonical);await select('#words',before)}
        row.groups.push(stage);
      }
      for(const base of [1,0]){
        stage='QR-01.legacy.'+base;
        await click('#clear');await click('#legacy');
        await loc('.lg-options select').nth(1).selectOption(String(base));
        await select('.legacy textarea',canonical);await select('.legacy input[placeholder="±"]','0');
        await button('Reveal result').click();
        await p.getByText('Full-secret text QR',{exact:true}).click();
        await click('#legacy-output details button');await button('Reveal full-secret QR').click();
        check('decoded',(await ask({op:'decode',words:canonical,bits:128,type:'words',png:await qrCanvas()})).decoded);
        await closeQR();
        check('remasked',await no('#qr-modal')&&!(await visible('.legacy textarea')));
      }
      await click('#clear');
      check('cleanup',await no('#qr-modal,canvas,#words,.legacy textarea'));
    };
    const make=async()=>{
      const flex=ed==='B4'&&page==='expert';
      const goals=[50,62,75,87,100],fixed=[55,67,80,92,105];
      const sample=n=>'1234564326513'.repeat(15).slice(0,n);
      const source=async(bits,method,rule)=>{
        await click('#clear');await click('#create');
        if(await visible('#agree')){await tick('#agree');await click('#enter')}
        await choose('#network','testnet');await tick('#empty');await choose('#length',bits);await choose('#method',method);
        if(rule)await tick('#rule-'+rule);
      };
      const start=async()=>{await tick('#review');await click('#begin')};
      const rows=async()=>{
        await loc('.address > strong').first().waitFor();
        return loc('.address').evaluateAll(items=>items.map(el=>[el.querySelector('code').textContent,el.querySelector('strong').textContent]));
      };
      stage='MAKE-01.guards';
      await source(128,'device');
      await click('#begin');
      check('consent',await visible('.fault')&&await no('#reveal'));
      await tick('#empty',false);await select('#pass','test input');await select('#repeat','different input');
      await start();
      check('repeat',await visible('.fault')&&await no('#reveal'));
      await select('#repeat','test input');
      check('resetReview',!(await p.isChecked('#review')));
      await start();
      check('explicit',await visible('#reveal')&&await no('#phrase'));
      await click('#clear');
      check('cancel',await no('#reveal,#pass,#repeat'));
      for(let idx=0;idx<lengths.length;idx++){
        const bits=lengths[idx],goal=goals[idx],n=fixed[idx];
        const rules=[null];
        if(flex)rules.push('ian',...([128,256].includes(bits)?['literal']:[]));
        for(const method of ['physical','digital','hybrid','device',...(flex?['ian']:[])]){
          const byRoll=['physical','digital'].includes(method);
          for(const rule of (byRoll?rules:[null])){
            const selected=rule||(method==='ian'?'ian':'seed');
            stage='MAKE-01.'+bits+'.'+method+'.'+selected;
            await source(bits,method,byRoll&&flex?selected:null);
            check('source',await p.inputValue('#method')===method&&await p.inputValue('#length')===String(bits));
            let record=sample(n),deterministic=byRoll||method==='ian';
            if(method==='ian')await select('#dice-faces',record);
            await start();
            if(byRoll||method==='hybrid'){
              const flexible=byRoll&&flex;
              check('rules',await visible('#rule-seed')===flexible);
              if(flexible){
                check('literalAllowed',await p.isEnabled('#rule-literal')===[128,256].includes(bits));
              }else{
                check('fixedCount',(await p.textContent('h1')).includes(''+n)&&await no('#generate-first,#generate-mixed,#add-count'));
              }
              if(method==='digital'){
                // Public deterministic draw sequence in this disposable test page
                // only. The output comparator uses the displayed record.
                await p.evaluate(()=>{
                  let offset=0;
                  Object.defineProperty(crypto,'getRandomValues',{configurable:true,value(buffer){
                    for(let j=0;j<buffer.length;j++)buffer[j]=offset++&255;
                    return buffer;
                  }});
                });
                await button('Roll once').click();
                check('incomplete',await p.isDisabled('#generate'));
                if(flexible){
                  for(const count of [goal-1,goal,goal+1,goal+17]){
                    const before=(await loc('code.rolls:visible').first().innerText()).replace(/\s+/g,'');
                    await select('#add-count',String(count-before.length));await click('#batch');
                    const current=(await loc('code.rolls:visible').first().innerText()).replace(/\s+/g,'');
                    check('append'+count,current.length===count&&current.startsWith(before));
                    check('volume'+count,await visible('#weak-seed')===(count<goal));
                  }
                  await tick('#rule-'+(selected==='ian'?'seed':'ian'));await tick('#rule-'+selected);
                }else{
                  await click('#batch');
                  check('completeLock',await p.isDisabled('#batch')&&await button('Roll once').isDisabled());
                }
                record=(await loc('code.rolls:visible').first().innerText()).replace(/\s+/g,'');
                check('recordLength',record.length===(flexible?goal+17:n));
                await p.evaluate(()=>{delete crypto.getRandomValues});
              }else{
                if(flexible){
                  for(const count of [goal-1,goal,goal+1,goal+17]){
                    record=sample(count);
                    await select('#first',record);
                    check('volume'+count,await visible('#weak-seed')===(count<goal));
                  }
                  await tick('#rule-'+(selected==='ian'?'seed':'ian'));await tick('#rule-'+selected);
                  check('retain',await p.inputValue('#first')===record);
                }else{
                  await select('#first',record.slice(0,-1));await select('#second',record.slice(0,-1));
                  check('partial',await p.isDisabled('#generate'));
                  await select('#first',record+'1');await select('#second',record+'1');
                  check('extra',await p.isDisabled('#generate'));
                  await select('#first',record);await select('#second','');
                  check('twoRequired',await p.isDisabled('#generate'));
                }
                await select('#second',record);
              }
              check('ready',await visible('#generate')&&await p.isEnabled('#generate'));
              await click('#generate');
            }
            await wait('#reveal');check('masked',await no('#phrase,#first,#second'));
            await click('#reveal');
            const words=await loc('#phrase').textContent();
            const ref=await ask({op:'check',words,bits,...deterministic?{rule:selected,rolls:record}:{}});
            check('checksum',ref.checksum);
            if(deterministic)check('deterministic',ref.deterministic);
            await click('#hide');await button('Resume').click();
            check('hiddenOnResume',await no('#phrase'));
            await click('#reveal');check('preserved',words===await loc('#phrase').textContent());await click('#reveal');
            const compare=idx===0||flex&&method==='physical';
            let expected;
            if(compare){
              await button('Show rehearsal addresses').click();
              expected=await rows();
              check('addresses',(await ask({op:'check',words,bits,rows:expected})).rows);
            }
            await button('Clear & rehearse recovery').click();
            check('blank',await no('#phrase,.address,.restore-key')&&await p.inputValue('#words')==='');
            check('formats',String(await options('#inputMode'))===(flex?'words,hex,binary,dice':'words,hex,binary'));
            if(compare){
              await choose('#network','testnet');await tick('#empty');
              if(flex&&method==='physical'){
                await choose('#inputMode','dice');await choose('#dice-length',bits);await choose('#dice-source',selected);await select('#dice-faces',record);
              }else await select('#words',words);
              await click('#derive');const actual=await rows();
              check('rehearsal',JSON.stringify(expected)===JSON.stringify(actual));
              await click('#reveal');
              check('sameWords',words===await loc('#phrase').textContent());
              if(flex&&method==='physical'){
                await choose('#dice-source',selected==='ian'?'seed':'ian');
                check('invalidated',await no('#phrase,#dice-result,.address'));
              }
            }
            row.groups.push(stage);
          }
        }
      }
      stage='MAKE-01.rejection';
      await source(128,'physical',flex?'seed':null);await start();
      const reject='6'.repeat(55);
      await select('#first',reject);await select('#second',reject);
      await click('#generate');
      check('rejected',/Batch rejected/i.test(await p.innerText('main'))&&await no('#phrase,#reveal'));
      await click('#clear');
      check('cleanup',await no('#phrase,#words,#first,#second'));
    };

    try {
      if(mode==='qr')await qr();else await make();
      check('events',Object.values(row.events).every(n=>!n));
      row.complete=true;
    }catch(err){
      row.failure={stage,kind:err.name,inputMismatch:err.message.includes('fixture mismatch'),lines:Array.from(err.stack.matchAll(/matrix\.cjs:(\d+)/g),m=>Number(m[1]))};
    }finally{await c.close()}
    console.log(ed,page,Object.keys(row.checks).length,row.failure||'complete',Object.keys(row.checks).filter(k=>!row.checks[k]));
  }
  try {
    for(const ed of (process.env.ONLY_ED?[process.env.ONLY_ED]:['B2','B3','B4'])){
      const forms=process.env.ONLY_FORM?[process.env.ONLY_FORM]:['expert','workbench'];
      if(process.env.SERIAL){for(const form of forms)await exercise(ed,form)}
      else await Promise.all(forms.map(page=>exercise(ed,page)));
    }
  } finally{await b.close()}
}
run().catch(err=>{results.failure=err.name;results.sandboxReadOnly=err.message.includes('Read-only file system')}).finally(()=>{
  pipe.stdin.end();
  results.passed=results.rows.reduce((s,r)=>s+Object.values(r.checks).filter(Boolean).length,0);
  results.incomplete=results.rows.filter(r=>!r.complete).length;
  fs.writeFileSync(dest,JSON.stringify(results,null,2)+'\n',{flag:'wx'});
  if(results.failure||results.incomplete)process.exitCode=1;
});
