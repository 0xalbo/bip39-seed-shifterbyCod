'use strict';
const chromium=require('playwright')[process.env.ENGINE||'chromium'];
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const results={};
async function run(browser,variant,edition) {
    const url=pathToFileURL(path.resolve(__dirname,'../targets',variant,edition,'release/workbench.html')).href;
    const data=results[variant+'-'+edition]={complete:false,external:0,errors:0,recovered:0,checks:{}};
    const context=await browser.newContext({offline:true,acceptDownloads:false,serviceWorkers:'block',permissions:[]});
    context.setDefaultTimeout(14000);
    await context.route('**/*', r=>{
        if(r.request().url().split('#')[0]===url)return r.continue();
        data.external++;return r.abort();
    });
    await context.routeWebSocket('**/*',ws=>{data.external++;return ws.close()});
    const page=await context.newPage();
    page.on('pageerror',()=>data.errors++);
    const el=q=>page.locator(q);
    const click=q=>el(q).click();
    const check=(label,ok)=>{data.checks[label]=Boolean(ok)};
    const sample='abandon '.repeat(11)+'about';
    let phase='start';
    try{
        await page.goto(url);
        for(const size of [2,3]) {
            phase='make'+size;
            await click('#split');
            if(await el('#original').inputValue()!==sample)throw Error('unexpected example');
            check('publicExample'+size,true);
            await el('#threshold').selectOption(String(size));
            await el('#trust').check();
            await click('#make');
            const parts=[];
            for(let i=0;i<size;i++){
                phase='record'+size+'_'+i;
                await click('#showShare');
                const text=await el('#shareWords').textContent();
                check('format'+size+'_'+i,text.split(' ').length===20&&!parts.includes(text));
                parts.push(text);
                if(!i){
                    await click('#nextShare');
                    check('rejectEmptyTranscription'+size,await el('.fault').isVisible()&&await el('#verifyShare').isVisible());
                }
                await el('#verifyShare').fill(text);
                check('hiddenDuringEntry'+size+'_'+i,!(await el('#shareWords').count()));
                await click('#nextShare');
            }
            await el('#drill').waitFor();
            check('transcriptionCleared'+size,!(await el('#original,#verifyShare,#shareWords').count()));
            const pairs=size===2?[[1,0]]:[[0,1],[2,0],[1,2]];
            for(const [a,b] of pairs){
                const tag=size+'_'+a+b;
                phase='combine'+tag;
                if(await el('#split').isVisible())await click('#split');
                await click('#drill');
                await el('#threshold').selectOption(String(size));
                await el('#profile').selectOption({index:1});
                await el('#shareA').fill(parts[a]);
                if(!a||size===2){
                    for(const [name,value] of [['missing',''],['duplicate',parts[a]]]){
                        phase=name+tag;
                        await el('#shareB').fill(value);
                        await click('#combine');
                        await el('.fault').waitFor();
                        check(phase,!(await el('#words').count())&&await el('#shareA').isVisible()&&await el('#combine').isEnabled());
                    }
                }
                phase='roundtrip'+tag;
                await el('#shareB').fill(parts[b]);
                await click('#combine');
                const restored=await el('#words').inputValue()===sample;
                if(restored)data.recovered++;
                check(phase,restored&&!(await el('#shareA,#shareB').count()));
                phase='clear'+tag;
                await click('#clear');
                await el('#split').waitFor();
                check(phase,!(await el('#words,#original,#shareWords,#shareA,#shareB,#verifyShare').count()) &&
                    !(await page.locator('body').innerText()).includes(sample));
            }
            parts.fill('');
        }
        data.complete=true;
    } catch(err){
        data.stoppedAt=phase;
        data.errorLine=Number(err.stack?.match(/split\.cjs:(\d+):/)?.[1]||0);
    } finally {
        await context.close();
        check('noRequests',data.external===0);check('noErrors',data.errors===0);
        data.failed=Object.keys(data.checks).filter(k=>!data.checks[k]);
        data.total=Object.keys(data.checks).length;
        const {checks,...summary}=data;
        console.log(variant,edition,JSON.stringify(summary));
    }
}
(async()=>{
    const b=await chromium.launch({headless:true,args:process.env.ENGINE==='firefox'?[]:['--disable-background-networking','--disable-sync','--disable-component-update','--disable-extensions','--host-resolver-rules=MAP * ~NOTFOUND']});
    try {
        await Promise.all(['Flexible-Dice'].flatMap(variant=>['B2','B3','B4'].map(e=>run(b,variant,e))));
    } finally {
        await b.close();
        fs.writeFileSync(path.resolve(__dirname,'results.json'),JSON.stringify(results,null,2)+'\n');
    }
    if(Object.values(results).some(x=>!x.complete||x.failed.length))process.exitCode=1;
})().catch(()=>{console.error('runner failed');process.exitCode=2});
