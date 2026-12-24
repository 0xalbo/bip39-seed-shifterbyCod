import {pick} from './lib.mjs';
export async function restore(p,shares,pw,{known,enter}={}){
  await p.click('header button.brand');await p.click('#slip39');await p.click('#slip-open-restore');
  for(let i=1;i<shares.length;i++)await p.click('#slip-add');
  const f=p.locator('.native-line input');for(let i=0;i<shares.length;i++)await f.nth(i).fill(shares[i]);
  if(pw==='')await p.check('#slip-empty');else{await p.fill('#slip-pass',pw);await p.fill('#slip-repeat',pw);}
  if(known!==undefined)await p.fill('#slip-reference',known);
  await p.click('#slip-run');return outcome(p);
}
export async function outcome(p){
  await p.waitForFunction(()=>document.querySelector('.native39 .address')||[...document.querySelectorAll('.fault')].some(x=>x.textContent),null,{timeout:40000});
  const a=await p.locator('.native39 .address strong').allInnerTexts();
  if(a.length)return {addresses:a,notes:(await p.locator('.native39 p').allInnerTexts()).join(' | ')};
  return {error:(await p.locator('.fault').allInnerTexts()).filter(Boolean).join('|')};
}
export async function setup(p,c){ // c: bits kind groups need pw
  await p.click('header button.brand');await p.click('#slip39');await pick(p,'slip-length',String(c.bits));await pick(p,'slip-mode',c.kind);
  if(c.kind==='groups'){await pick(p,'slip-groups',String(c.groups.length));await pick(p,'slip-required',String(c.need));}
  if(c.kind!=='one')for(const [i,[k,n]] of c.groups.entries()){await pick(p,'slip-total-'+i,String(n));await pick(p,'slip-need-'+i,String(k));}
  if(c.pw)await(async()=>{await p.fill('#slip-pass',c.pw);await p.fill('#slip-repeat',c.pw)})();else await p.check('#slip-empty');
}
export async function shares(p){const n=await p.locator('#slip-pick option').count()||1;const out=[];
  for(let i=0;i<n;i++){if(n>1)await p.selectOption('#slip-pick',String(i));await p.click('#slip-reveal');out.push((await p.locator('ol.native-words li').allInnerTexts()).join(' '));}return out;}
