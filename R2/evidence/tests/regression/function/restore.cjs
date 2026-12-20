'use strict';
// BUILD_ROOT/<B2|B3|B4>/release/workbench.html must have been inspected before testing.
// No credentials, external sites, clipboard, persistent profile, screenshots, trace, devices or exports.
const {chromium} = require('playwright');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs'), path = require('node:path');
const {pathToFileURL} = require('node:url');
const root = path.resolve(process.env.BUILD_ROOT || 'targets/Flexible-Dice');
const id = process.env.RUN_ID || 'flexible';
if (!/^[a-zA-Z0-9_-]+$/.test(id)) throw new Error('Invalid run ID');
const outfile = path.join(__dirname, id+'-restore.json');
const v = JSON.parse(execFileSync(process.env.OFFLINE_PYTHON,
    ['-I','-B',path.join(__dirname,'vectors.py'),'--pipe-to-test'], {stdio:['ignore','pipe','ignore']}));
const results = {run:id, independentVectorSanity:true, editions:{}};
async function run(browser, edition) {
    const file = path.join(root,edition,'release','workbench.html');
    const url = pathToFileURL(file).href;
    const data = results.editions[edition] = {complete:false, externalRequests:0, pageErrors:0,
        unexpectedActions:0, rowsCompared:0, rowsMatching:0, observations:{}, tests:{}};
    const ctx = await browser.newContext({offline:true,serviceWorkers:'block',acceptDownloads:false,permissions:[]});
    ctx.setDefaultTimeout(18000);
    await ctx.route('**/*', route => {
        const u = route.request().url().split('#')[0];
        if (u === url) return route.continue();
        data.externalRequests++;
        return route.abort();
    });
    await ctx.routeWebSocket('**/*', ws => { data.externalRequests++; return ws.close(); });
    const page = await ctx.newPage();
    page.on('pageerror', () => data.pageErrors++);
    page.on('popup', async popup => {data.unexpectedActions++; await popup.close();});
    page.on('dialog', async dialog => {data.unexpectedActions++; await dialog.dismiss();});
    page.on('download', async dl => {data.unexpectedActions++; await dl.cancel();});
    const loc = css => page.locator(css);
    const fill = (css,s) => loc(css).fill(s);
    const choose = (css,s) => loc(css).selectOption(s);
    const check = (name,ok) => {data.tests[name] = Boolean(ok);};
    const obs = data.observations;
    const distinctMatches = new Set();
    const base = v.samples[12], two = base.rows.slice(0,2);
    const reference = loc('[data-reference-state]');
    const rows = loc('.address');
    let phase='start';
    const field = loc('#words'), verify = loc('#derive');
    async function words(input) {await field.fill(input);await field.blur();}
    async function references(a='',b='') {await fill('#reference',a); await fill('#reference2',b);}
    async function verifyState(name, wanted, expected=two) {
        phase = name;
        await verify.click();
        await loc('[data-reference-state],.fault').first().waitFor({state:'visible'});
        if (!await reference.count()) {
            check(name+'_state',wanted==='fault' && !(await rows.count()));
            return 'fault';
        }
        const state = await reference.getAttribute('data-reference-state');
        if (wanted) check(name+'_state', state === wanted);
        const actual = await rows.evaluateAll(nodes => nodes.map(el => ({
            path:el.querySelector('code').textContent, address:el.querySelector('strong').textContent
        })));
        data.rowsCompared += expected.length;
        const matched = expected.filter((r,i)=> r.address===actual[i]?.address && r.path===actual[i]?.path).length;
        expected.forEach((r,i)=> {
            if (r.address===actual[i]?.address && r.path===actual[i]?.path) distinctMatches.add([r.path,r.address].join('|'));
        });
        data.rowsMatching += matched;
        check(name+'_rows', matched===expected.length && actual.length===expected.length);
        return state;
    }
    async function bad(name, input, error, submitError) {
        phase=name;await words(input);
        if (obs.liveWordCheck) {
            check(name, await verify.isDisabled() && !(await rows.count()) &&
                error.test(await loc('#word-status').textContent()));
        } else {
            await verify.click();
            check(name, !(await rows.count()) && submitError.test(await loc('.fault').textContent()));
        }
    }
    try {
        phase='workbench';
        await page.goto(url);
        await loc('#restore').click();
        phase='precheck';
        obs.liveWordCheck=Boolean(await loc('#word-status').count());
        check('demo_fixture', await field.inputValue()===base.input);
        await words(base.input);
        check('valid', await verify.isEnabled());
        await verify.click();
        check('empty_passphrase_consent', /explicitly select empty/.test(await loc('.fault').textContent()) && !(await rows.count()));
        await loc('#empty').check();
        await verifyState('public_bip84', 'unverified');
        const dictionaryError = base.input.split(' ');
        dictionaryError[4] = 'zzzzzzzz';
        const lengthMessage=/Expected 12, 15, 18, 21 or 24 English words/;
        await bad('unknown_word',dictionaryError.join(' '),/Check word 5\./,/Unknown English word at position 5\./);
        if (obs.liveWordCheck) {
            await loc('#word-edit').click();
            check('edit_target',await field.evaluate(el=>el.selectionStart===32 && el.selectionEnd===40));
        }
        await bad('invalid_checksum',Array(12).fill(v.words[0]).join(' '),/Checksum failed/,/Invalid BIP39 checksum/);
        await bad('eleven_words',Array(11).fill(v.words[0]).join(' '),/11 words/,lengthMessage);
        await bad('twentyfive_words',Array(25).fill(v.words[0]).join(' '),/25 words/,lengthMessage);
        await bad('non_english',base.input.replace('abandon','abändon'),/Check word 1\./,/Unknown English word at position 1\./);
        await words(base.input.toUpperCase());
        obs.acceptsUppercaseWords = await verify.isEnabled() &&
            (await verifyState('uppercase_words',edition==='B2'?'fault':'unverified')) === 'unverified';
        if (!obs.acceptsUppercaseWords) {
            check('uppercase_hint',obs.liveWordCheck ? /lowercase/.test(await loc('#word-status').textContent()) :
                /Unknown English word at position 1\./.test(await loc('.fault').textContent()));
        }
        await words('  '+base.input.split(' ').join(' \n\t ')+'  ');
        await verifyState('whitespace_words','unverified');
        for(const n of [15,18,21,24]) {
            await words(v.samples[n].input);
            await verifyState('word_count_'+n,'unverified',v.samples[n].rows);
        }
        await words(base.input);
        phase='profiles';
        for(const [kind,expected] of Object.entries(v.profiles)) {
            await choose('#script',kind);
            await verifyState('profile_'+kind,'unverified',expected);
        }
        await choose('#script','84');
        await choose('#network','testnet');
        await choose('#change','1');
        await fill('#account','1');await fill('#index','5');
        await verifyState('testnet_change','unverified',v.alternate);
        await choose('#network','mainnet');await choose('#change','0');await fill('#account','0');await fill('#index','0');
        phase='passphrase';
        await loc('#empty').uncheck(); await fill('#pass','TREZOR');
        await verifyState('public_passphrase','unverified',v.passphrase);
        await fill('#pass','caf\u00e9');
        await verifyState('composed_passphrase','unverified',v.unicode);
        await fill('#pass','cafe\u0301');
        await verifyState('decomposed_passphrase','unverified',v.unicode);
        await loc('#empty').check();
        phase='reference';
        const [a,b]=two.map(r=>r.address);
        await references(a,b);await verifyState('practice_match','rehearsal');
        await choose('#source','trusted');
        await references(a);await verifyState('single_match','partial');
        await references(a,b);await verifyState('trusted_match','matched');
        await references(b,a);await verifyState('wrong_paths','mismatch');
        check('blocked_exports_reveal',!(await loc('#reveal').count()) && !(await page.getByText('Watch-only exports',{exact:true}).count()));
        await references(a); await verifyState('single_cannot_clear_pair','pending');
        await choose('#source','practice'); await references(a,b);await verifyState('practice_cannot_clear_trusted','pending');
        await choose('#source','trusted'); await verifyState('pair_restored','matched');
        check('reveal_available_after_match',await loc('#reveal').isVisible());
        await references(a.toUpperCase(),b);
        const validFormatState = edition==='B2' ? 'mismatch' : 'matched';
        obs.acceptsUppercaseBech32=(await verifyState('uppercase_bech32',validFormatState))==='matched';
        await references(' '+a+' ',b);
        obs.acceptsOuterSpaces=(await verifyState('outer_spaces',validFormatState))==='matched';
        await references('BC'+a.slice(2),b); await verifyState('mixed_case_bech32','mismatch');
        await references(a,b);await verifyState('canonical_reference','matched');
        obs.nonconsecutiveOption=Boolean(await loc('#referencePath2').count());
        if(obs.nonconsecutiveOption) {
            await choose('#count','5');
            await choose('#referencePath2','4'); await references(a,base.rows[4].address);
            await verifyState('nonconsecutive','matched',base.rows);
            await choose('#count','2');
            await verify.click();
            check('out_of_range_pair',/Choose a distinct second path/.test(await loc('.fault').textContent()) && !(await rows.count()));
            await choose('#referencePath2','1');
        }
        phase='evm_checksum';
        await choose('#script','evm');
        const evm = v.profiles.evm;
        const [ea,eb]=evm.map(r=>r.address);
        const badCase=ea.replace(/[A-F]/,c=>c.toLowerCase());
        await references(badCase,eb);
        const checksumState=await verifyState('bad_eip55',null,evm);
        check('eip55_blocked',['checksum','mismatch'].includes(checksumState) && !(await loc('#reveal').count()));
        await references(ea,eb);await verifyState('canonical_eip55','matched',evm);
        await references(ea.toLowerCase(),eb);
        obs.acceptsLowercaseEvm=(await verifyState('lowercase_evm',validFormatState,evm))==='matched';
        if (obs.acceptsLowercaseEvm) check('evm_checksum_warning',/without a checksum/.test(await reference.textContent()));
        phase='english_list';
        await page.goto('about:blank');await page.goto(url+'#word-list');
        const list=loc('ol.lg-list li');
        await list.first().waitFor();
        const numbering=loc('section.legacy select');
        check('default_one_based',await numbering.inputValue()==='1');
        const lookup=loc('section.legacy input');
        for (const n of [1,0]){
            await choose('section.legacy select',String(n)); await fill('section.legacy input','');
            const full=await list.allTextContents();
            check('entire_list_base_'+n, full.length===2048 && full.every((s,i)=>s===(i+n)+' '+v.words[i]));
            for (const i of [0,3,2047]) {
                await lookup.fill(String(i+n));
                check('lookup_'+n+'_'+i,await list.count()===1 && await list.textContent()===(i+n)+' '+v.words[i]);
            }
            await lookup.fill(String(n?0:2048));check('invalid_lookup_base_'+n,!(await list.count()));
        }
        data.complete=true;
    } catch (e) {
        data.stoppedAt=phase;
        data.errorType=e.name==='TimeoutError'?'timeout':'other';
        data.errorLine=Number(e.stack?.match(/restore\.cjs:(\d+):/)?.[1]||0);
    } finally {
        await ctx.close();
        data.distinctMatchingRows=distinctMatches.size;
        check('no_external_request',!data.externalRequests);
        check('no_page_errors',!data.pageErrors);
        check('no_unexpected_actions',!data.unexpectedActions);
        data.total = Object.keys(data.tests).length;
        data.failed = Object.keys(data.tests).filter(k=>!data.tests[k]);
        const {tests,...summary}=data;
        console.log(edition, JSON.stringify(summary));
    }
}
(async ()=>{
    const browser = await chromium.launch({headless:true,args:['--disable-background-networking',
        '--disable-component-update','--disable-sync','--disable-extensions','--no-first-run',
        '--host-resolver-rules=MAP * ~NOTFOUND']});
    try {
        await Promise.all(['B2','B3','B4'].map(e=>run(browser,e)));
    } finally {
        await browser.close();
        fs.writeFileSync(outfile,JSON.stringify(results,null,2)+'\n');
    }
    if (Object.values(results.editions).some(x=>!x.complete||x.failed.length)) process.exitCode=1;
})().catch(()=>{console.error('Offline test runner failed');process.exitCode=2;});
