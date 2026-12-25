// Makes disposable wallets in every page and saves them for wallets.py, which checks them with other libraries.
// PKG=<folder with the unpacked packages> node tests/wallets.mjs wallets.json
import {open,priv,pick} from './lib.mjs';import {setup} from './slip.mjs';import fs from 'fs';
const out=[];let requests=0;const errors=[];
const sets=[{bits:128,kind:'many',groups:[[2,3]],pw:''},{bits:256,kind:'many',groups:[[3,5]],pw:'Test 1!'},{bits:128,kind:'one',groups:[[1,1]],pw:''},{bits:256,kind:'groups',need:2,groups:[[1,1],[2,2],[2,3]],pw:'x'}];
await Promise.all(['B2','B3','B4'].flatMap(e=>['expert','workbench'].map(async g=>{
  const {p,browser,log}=await open(e,g);p.stay=true;p.setDefaultTimeout(20000);await priv(p);
  const home=async()=>{await p.click('header button.brand');if(await p.locator('#leave-yes').count())await p.click('#leave-yes');};
  for(const bits of ['128','160','192','224','256']){
    await home();await p.click('#create');await pick(p,'length',bits);await pick(p,'method','device');await p.check('#empty');await p.check('#review');await p.click('#begin');
    await p.waitForSelector('#reveal');await p.click('#reveal');const words=(await p.locator('#phrase').innerText()).replace(/\s+/g,' ').trim();
    await p.click('#copy-skip');await p.locator('main button:has-text("Show rehearsal addresses")').click();await p.waitForSelector('.address strong');
    out.push({kind:'bip39',edition:e,page:g,words,address:await p.locator('.address strong').first().innerText()});
  }
  for(const c of sets){
    await home();await setup(p,c);await p.click('#slip-run');await p.waitForSelector('#slip-reveal');
    const n=await p.locator('#slip-pick option').count()||1,shares=[];
    for(let i=0;i<n;i++){if(n>1)await p.selectOption('#slip-pick',String(i));await p.click('#slip-reveal');shares.push((await p.locator('ol.native-words li').allInnerTexts()).join(' '));}
    await p.click('#copy-skip');
    out.push({kind:'slip39',edition:e,page:g,shares,groups:c.groups,need:c.need||1,passphrase:c.pw,address:(await p.locator('.native39 .address').first().innerText()).match(/bc1q\w+/)[0]});
  }
  requests+=log.requests.filter(u=>!/^(file|blob|data):/.test(u)).length;errors.push(...log.errors);await browser.close();
})));
fs.writeFileSync(process.argv[2],JSON.stringify(out));console.log(out.length,'wallets, network requests',requests,'page errors',errors.length);
if(out.length!==54||requests||errors.length)process.exitCode=1;
