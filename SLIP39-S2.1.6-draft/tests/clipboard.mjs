// Real copies and real pastes: what lands on the clipboard must be exactly what the page shows. Made-up examples only.
// PKG=<folder with the five unpacked packages> node tests/clipboard.mjs B2|B3|B4 expert|workbench
import {open,priv,pick,save,chromium} from './lib.mjs';import fs from 'fs';import crypto from 'crypto';
const [ed,pg]=process.argv.slice(2),b=await chromium.launch(),T=[];const t=(n,ok,i='')=>T.push({n,ok:!!ok,i:String(i).slice(0,200)});
const {p,ctx}=await open(ed,pg,{browser:b,ctx:{permissions:['clipboard-read','clipboard-write']}});p.stay=true;p.setDefaultTimeout(6000);
const pad=await ctx.newPage();await pad.setContent('<textarea></textarea>');await p.bringToFront();
const paste=async()=>{await pad.bringToFront();await pad.fill('textarea','');await pad.focus('textarea');await pad.keyboard.press('Control+V');const v=await pad.inputValue('textarea');await p.bringToFront();return v;};
const home=async()=>{await p.click('header button.brand');if(await p.locator('#leave-yes').count())await p.click('#leave-yes');};
const list=f=>fs.readFileSync(new URL('./fixtures/'+f,import.meta.url),'utf8').trim().split(/\s+/),roll=n=>Array.from({length:n},()=>crypto.randomInt(1,7)).join('');
try{
  await priv(p);await p.click('#legacy');
  for(const [tab,words,len] of [['bip39',list('bip39-english.txt'),[12,24]],['slip39',list('slip39-english.txt'),[20]]]){
    if(tab==='slip39')await p.click('#legacy-slip39');
    for(const op of ['restore','disguise'])for(const base of [1,0])for(const shift of [1,-10,crypto.randomInt(3,1000),-crypto.randomInt(3,900000)]){
      const n=len[crypto.randomInt(len.length)],src=Array.from({length:n},()=>crypto.randomInt(words.length)),N=words.length,out=src.map(x=>(((x+(op==='restore'?-shift:shift))%N)+N)%N);
      const sel=p.locator('main select');await sel.nth(0).selectOption(op);await sel.nth(1).selectOption(String(base));
      await p.locator('main textarea').first().fill(src.map(x=>words[x]).join(' '));await p.locator('main input:visible').first().fill(String(shift));await p.locator('main button:has-text("Reveal result")').click();
      for(const [k,want] of [['words',out.map(x=>words[x]).join(' ')],['numbers',out.map(x=>x+base).join(' ')]]){
        await p.locator('#legacy-output button:text-is("Copy '+k+'")').click();await p.locator('#legacy-copy-panel button:has-text("Confirm copy")').click();await p.waitForFunction(()=>/copied/i.test(document.querySelector('.lg-copy-status')?.textContent||''),null,{timeout:4000}).catch(()=>{});
        const got=await paste();t(`${tab} ${op} ${base}-based shift ${shift} ${k}`,got.replace(/[\s,]+/g,' ').trim()===want,got+' | want '+want);}
      await p.locator('main button:has-text("Clear input")').click();}}
  for(const method of ['physical','digital']){await home();await p.click('#create');await pick(p,'length','128');await pick(p,'method',method);await p.check('#empty');await p.check('#review');await p.click('#begin');
    let want;if(method==='physical'){want=roll(55);await p.fill('#first',want);if(await p.locator('main button:has-text("Review first entry")').count())await p.locator('main button:has-text("Review first entry")').click();}else await p.locator('main button:has-text("Roll once")').click();
    await p.locator('main button:has-text("Copy")').first().click();await p.click('#confirm-roll-copy');await p.waitForTimeout(200);const got=await paste();t(method+' dice rolls',want?got===want:/^[1-6]$/.test(got),got);}
}catch(e){t('stopped',false,e)}
save(`clipboard/${ed}_${pg}.json`,T);console.log(ed,pg,'passed',T.filter(x=>x.ok).length,'of',T.length);for(const x of T.filter(x=>!x.ok).slice(0,8))console.log('  FAIL',x.n,'|',x.i);await b.close();if(T.some(x=>!x.ok))process.exitCode=1;
