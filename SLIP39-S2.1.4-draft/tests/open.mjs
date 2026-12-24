// Checks for the points S2.1.3 left open: SSF-14, SSF-15 and the cosmetic list (SSC) of the audit. Public examples only.
// PKG=<folder with the five unpacked packages> node tests/open.mjs S14 B2|B3|B4 expert|workbench   (S14 S15 C01 C03 C08 C09, or all)
// PKG=... node tests/open.mjs pages          (cards, records, start pages and links in all packages)
import {open,priv,text,pick,save,chromium,PKG,DIR} from './lib.mjs';import fs from 'fs';import path from 'path';import crypto from 'crypto';import {pathToFileURL} from 'url';
const [part,ed,pg]=process.argv.slice(2),b=await chromium.launch(),T=[];
const t=(n,ok,i='')=>T.push({n:`${ed||''} ${pg||''} ${n}`.trim(),ok:!!ok,i:String(i).replace(/\s+/g,' ').slice(0,260)});
const O=async(opt={})=>{const o=await open(ed,pg,{browser:b,...opt});o.p.stay=true;o.p.setDefaultTimeout(6000);return o;};
const home=async p=>{await p.click('header button.brand');if(await p.locator('#leave-yes').count())await p.click('#leave-yes');};
const pro=ed==='B4'&&pg==='expert',PH='abandon '.repeat(11)+'about';
const A0='bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu',A1='bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g';
const restore=async(p,ref='',script='')=>{await home(p);await p.click('#restore');await p.fill('#words',PH);await p.check('#empty');if(script)await p.selectOption('#script',script);if(ref){await p.selectOption('#source','trusted');await p.fill('#reference',ref);}await p.click('#derive');await p.waitForSelector('.address strong',{timeout:15000});};
const state=p=>p.locator('[data-reference-state]').first();
const begin=async(p,m,bits='128')=>{await p.click('#create');await pick(p,'length',bits);await pick(p,'method',m);await p.check('#empty');await p.check('#review');await p.click('#begin');};
const roll=n=>Array.from({length:n},()=>crypto.randomInt(1,7)).join('');
// A JPEG with the metadata a phone writes: EXIF with an orientation, a color profile segment, a comment and data after the picture.
function phone(jpeg,orientation){
  const seg=(k,d)=>{const h=Buffer.alloc(4);h[0]=255;h[1]=k;h.writeUInt16BE(d.length+2,2);return Buffer.concat([h,d]);};
  const tiff=Buffer.from('4d4d002a00000008000101120003000000010000000000000000','hex');tiff.writeUInt16BE(orientation,18);
  return Buffer.concat([jpeg.subarray(0,2),seg(0xe1,Buffer.concat([Buffer.from('Exif\0\0','latin1'),tiff])),seg(0xe2,Buffer.concat([Buffer.from('MPF\0','latin1'),Buffer.alloc(60)])),seg(0xfe,Buffer.from('test')),jpeg.subarray(2),Buffer.alloc(5000,7)]);
}
const F={
async S14(){
  const {p,ctx}=await O();await priv(p);await restore(p);
  const shown=async s=>{const l=p.locator('main '+s);for(let i=0;i<await l.count();i++)if(await l.nth(i).isVisible())return true;return false;};
  const tools=async()=>({exports:await shown('summary:has-text("Watch-only exports")'),words:await shown('#reveal'),key:await shown('.restore-key')});
  t('state is unverified',await state(p).getAttribute('data-reference-state')==='unverified');
  let x=await tools();t('no reference: address shown, exports and words closed',await shown('.address strong')&&!x.exports&&!x.words&&!x.key,JSON.stringify(x));
  t('the page says why',/This wallet is not confirmed/.test(await text(p))&&await p.locator('#no-reference').count());
  if(!await p.locator('#no-reference').count()){await ctx.close();return;}
  await p.check('#no-reference');x=await tools();t('after the confirmation everything opens',x.exports&&x.words,JSON.stringify(x));const key=x.key;
  await p.click('#reveal');t('words can be shown',await p.locator('#phrase').count());await p.uncheck('#no-reference');x=await tools();t('taking it back closes everything and hides the words',!x.exports&&!x.words&&!x.key&&!await p.locator('#phrase').count());
  await p.check('#no-reference');await restore(p);t('every new restore asks again',!(await tools()).exports&&!await p.isChecked('#no-reference'));
  await restore(p,A0);x=await tools();t('with a matching address there is no extra step',x.exports&&x.words&&x.key===key&&!await p.locator('#no-reference').count(),JSON.stringify(x));
  await restore(p,A1);x=await tools();t('with a wrong address everything stays closed',!x.exports&&!x.words&&!x.key&&!await p.locator('#no-reference').count());
  await home(p);await begin(p,'device');await p.waitForSelector('#reveal');await p.click('#copy-skip');await p.locator('main button:has-text("Show rehearsal addresses")').click();await p.waitForSelector('.address strong');
  t('a wallet made here needs no extra step',await shown('summary:has-text("Watch-only exports")')&&!await p.locator('#no-reference').count());await ctx.close();},
async S15(){
  const {p,ctx,log}=await O();await priv(p);await restore(p);if(await p.locator('#no-reference').count())await p.check('#no-reference');
  await p.click('#reveal');await p.locator('main summary:has-text("Full-secret QR")').click();await p.selectOption('#format','standard');await p.locator('main button:has-text("Open full-secret QR")').click();
  await p.locator('#qr-modal button:has-text("Reveal full-secret QR")').click();await p.waitForSelector('#qr-modal canvas');const qr=await p.evaluate(()=>document.querySelector('#qr-modal canvas').toDataURL());await p.keyboard.press('Escape');
  // Draw a desk photo in a blank page: paper on wood, uneven light, a little blur, the code at an angle.
  const c2=await b.newContext(),d=await c2.newPage();
  const photo=async(o)=>Buffer.from(await d.evaluate(async([qr,o])=>{const i=new Image();i.src=qr;await i.decode();const c=document.createElement('canvas');c.width=o.w;c.height=o.h;const g=c.getContext('2d'),s=o.part*Math.min(o.w,o.h);
    g.fillStyle='#8a6a4a';g.fillRect(0,0,o.w,o.h);for(let y=0;y<o.h;y+=o.h/40){g.fillStyle=`rgba(40,20,0,${.05+.1*Math.abs(Math.sin(y))})`;g.fillRect(0,y,o.w,o.h/90);}
    if(o.code!==false){g.save();g.translate(o.w*.5,o.h*.48);g.rotate(o.angle*Math.PI/180);if(o.blur)g.filter=`blur(${o.blur}px)`;g.fillStyle=o.invert?'#111':'#f4f1ea';g.fillRect(-s*.7,-s*.7,s*1.4,s*1.4);if(o.invert)g.filter+=' invert(1)';g.imageSmoothingEnabled=false;g.drawImage(i,-s/2,-s/2,s,s);g.restore();}
    const l=g.createLinearGradient(0,0,o.w,o.h);l.addColorStop(0,'rgba(255,255,230,.15)');l.addColorStop(1,'rgba(0,0,30,.35)');g.fillStyle=l;g.fillRect(0,0,o.w,o.h);
    const u=c.toDataURL(o.type||'image/jpeg',.85);c.width=0;return u.split(',')[1];},[qr,o]),'base64');
  const read=async(name,buffer,type='image/jpeg')=>{await home(p);await p.click('#restore');await p.fill('#words','');await p.locator('main button:has-text("Read QR code")').first().click();await p.locator('#qr-modal select').selectOption('standard');const s=Date.now();
    await p.locator('#qr-modal input[type=file]').setInputFiles({name,mimeType:type,buffer});
    await p.waitForFunction(()=>{const s=document.querySelector('#qr-modal [role=status]');return !s||/manual entry/.test(s.textContent);},null,{timeout:20000}).catch(()=>{});
    const use=p.locator('#qr-modal button:has-text("Replace input with scanned words")');if(await use.count())await use.click();
    const open=await p.locator('#qr-modal').count(),say=open?await p.locator('#qr-modal [role=status]').innerText({timeout:500}).catch(()=>''):'',got=(await p.inputValue('#words').catch(()=>'')).trim();if(await p.locator('#qr-modal').count())await p.keyboard.press('Escape');return {got,say,ms:Date.now()-s};};
  const good=async(n,buf,type)=>{const r=await read('photo',buf,type);t(n,r.got===PH,r.say+' '+r.ms+' ms');if(process.env.TIMES)console.log('   ',ed,pg,n,r.ms,'ms',(buf.length/1e6).toFixed(1)+' MB');};
  const none=async(n,buf,type,want=/entry|crop|MiB/i)=>{const r=await read('photo',buf,type);t(n,r.got===''&&want.test(r.say),r.say||r.got);};
  const base={w:4000,h:3000,part:.6,angle:4,blur:2};
  await good('plain PNG of the code',Buffer.from(qr.split(',')[1],'base64'),'image/png');
  await good('1900 x 1900 PNG',await photo({w:1900,h:1900,part:.8,angle:0,type:'image/png'}),'image/png');
  await good('12 megapixels',await photo(base));
  for(const o of [1,3,6,8])await good('12 megapixels, phone metadata, orientation '+o,phone(await photo({...base,angle:o*7}),o));
  await good('12 megapixels, small code',await photo({...base,part:.22,blur:1}));
  await good('12 megapixels, light code on dark',await photo({...base,invert:true}));
  await good('24 megapixels, portrait',phone(await photo({...base,w:4284,h:5712,angle:-12}),1));
  await good('50 megapixels',phone(await photo({...base,w:8160,h:6120,blur:4}),6));
  await good('progressive JPEG from another program',fs.readFileSync(new URL('./fixtures/progressive.jpg',import.meta.url)));
  await none('no code in the picture',await photo({...base,code:false}));
  await none('more than 50 megapixels is refused',await photo({...base,w:8192,h:6200}));
  await none('a side over 8192 pixels is refused',await photo({w:8300,h:900,part:.7,angle:0}));
  await none('over 20 MiB is refused',Buffer.concat([await photo(base),Buffer.alloc(21*1024*1024)]));
  await none('a broken JPEG is refused',(await photo(base)).subarray(0,300));
  await none('a renamed text file is refused',Buffer.from('not a picture '.repeat(20)));
  await none('WebP is refused',await photo({...base,w:1200,h:900,type:'image/webp'}),'image/webp');
  t('no network request and no page error',!log.requests.some(u=>!/^(file|blob|data):/.test(u))&&!log.errors.length,log.errors.join());await c2.close();await ctx.close();},
async C01(){
  const {p,ctx}=await O();await priv(p);const N=pro?53:55;
  await begin(p,'physical');const W=/Unusual dice pattern/;
  await p.fill('#first','6'.repeat(N));t('all sixes: warning',W.test(await text(p)));await p.fill('#first','123456'.repeat(10).slice(0,N));t('repeating rolls: warning',W.test(await text(p)));
  let r;do r=roll(N);while(/(.)\1{5}/.test(r)||[1,2,3,4,5,6].some(x=>r.split(x).length>N/2));await p.fill('#first',r);t('ordinary rolls: no warning',!W.test(await text(p)));
  await p.fill('#second',r.slice(0,-1)+(r.at(-1)==='1'?'2':'1'));t('different entries are named at once',/Entries differ\. Check the second entry\./.test(await text(p)));t('and cannot be used',!await p.locator('#generate').isVisible()||await p.locator('#generate').isDisabled());
  await p.fill('#second',r.match(/.{1,5}/g).join(' '));t('same rolls with spaces are accepted',await p.locator('#generate').isEnabled()&&!/Entries differ/.test(await text(p)));
  if(!pro){await p.fill('#first','6'.repeat(N));await p.fill('#second','6'.repeat(N));await p.click('#generate');await p.waitForTimeout(400);t('the warning is repeated on the result',!await p.locator('#reveal').count()||W.test(await text(p)));}
  if(pro){await home(p);await begin(p,'physical');await p.fill('#first',roll(51));t('51 rolls: enough, two more recommended',/You can generate now\. 2 more makes a rejected record very unlikely/.test(await text(p)),(await text(p,'.gbk-meter')));await p.fill('#first',roll(49));t('49 rolls: four more',/4 more to reach 53/.test(await text(p)));
    const q=6n**50n,m=1n<<128n;let v;do{r=roll(50);v=0n;for(const c of r)v=v*6n+BigInt(+c-1);}while(v<q-q%m);
    await home(p);await p.click('#restore');await p.selectOption('#inputMode','dice');await p.selectOption('#dice-source','seed');await p.selectOption('#dice-length','128');await p.fill('#dice-faces',r);await p.check('#empty');await p.click('#derive');await p.waitForTimeout(500);const x=await text(p,'body');t('a rejected record is explained at Restore',/This record alone never made a wallet/.test(x)&&/If you added rolls/.test(x)&&!/Never edit or pad/.test(x));}
  await ctx.close();},
async C03(){
  const {p,ctx}=await O();await priv(p);const M=/Full address mismatch/,I=/A reference is not a valid address\. Check it for a typing mistake/;
  const go=async(ref,script)=>{await restore(p,ref,script);return {x:await state(p).innerText(),label:await p.locator('.comparison').first().innerText(),closed:!await p.locator('main summary:has-text("Watch-only exports")').count()};};
  for(const [n,ref,script] of [['one wrong character',A0.replace('cr8','cr9')],['two swapped characters',A0.replace('te4','et4')],['mixed case',A0.replace('cr8','CR8')],['cut short',A0.slice(0,-3)],['words instead of an address','my address'],['0x address cut short','0x9858EfFD232B4033E47d90003D41EC34EcaEda9','evm']]){const r=await go(ref,script);t(n+': points at the typed address',I.test(r.x)&&!M.test(r.x)&&r.closed&&/not a valid address/.test(r.label),r.label+' | '+r.x);}
  for(const [n,ref,script] of [['another SegWit address',A1],['a Taproot address','bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr'],['a test network address','tb1qw508d6qejxtdg4y5r3zarvary0c5xw7kxpjzsx'],['an old address','1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2'],['another 0x address','0x52908400098527886E0F7030069857D2E4169EE7','evm']]){const r=await go(ref,script);t(n+': still a mismatch',M.test(r.x)&&r.closed&&/Mismatch/.test(r.label),r.x);}
  for(const [n,ref] of [['exact',A0],['capitals',A0.toUpperCase()],['spaces around',' '+A0+' ']]){const r=await go(ref);t(n+': still a match',/^Match/.test(r.label)&&!r.closed,r.label);}
  // The same words when SLIP39 shares are restored.
  const S=['alarm penalty academic acid darkness hairy hairy wrist length reward admit scared aspect junk gesture entrance presence junior alto payment','alarm penalty academic agency deliver makeup center best campus desire frequent sniff swing amuse daughter emission usher become memory kidney'];
  await home(p);await p.click('#slipRestore');await p.fill('#slip-share-1',S[0]);await p.click('#slip-add');await p.fill('#slip-share-2',S[1]);await p.check('#slip-empty');await p.fill('#slip-reference','bc1qsqs4ja3sm84vhtc7k3palld0nwga7tf47azjsx');await p.click('#slip-run');await p.locator('#kind-slip39').click().catch(()=>{});await p.waitForSelector('.native39 .address');t('SLIP39 restore: points at the typed address',/What you typed is not a valid address/.test(await text(p)),(await text(p)).slice(0,300));await ctx.close();},
async C08(){
  const {p,ctx}=await O({init:()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:async()=>{}}})}});await priv(p);await begin(p,'digital');await p.locator('main button:has-text("Roll once")').click();await p.locator('main button:has-text("Copy rolls")').first().click();await p.click('#confirm-roll-copy');await p.waitForTimeout(200);let x=await text(p);
  t('digital dice: fitting advice after a copy',/digits? copied\. Clear your clipboard history separately/.test(x)&&!/Retype the second/.test(x),x.match(/[^\n]*copied[^\n]*/)?.[0]);await ctx.close();},
async C09(){
  const {p,ctx}=await O();const a=p.locator('.collection-nav a');t('one link to the start page',await a.count()===1&&await a.innerText()==='Start page');if(!await a.count()){await ctx.close();return;}
  await p.selectOption('#theme','dark');t('it keeps the theme',/\.\.\/index\.html\?theme=dark$/.test(await a.getAttribute('href')));t('large enough to tap',(await a.boundingBox()).height>=24);
  await priv(p);let q=[];p.on('dialog',d=>{q.push(d.message());q.length>5?d.accept():d.dismiss()});await a.click();await p.waitForTimeout(200);t('a private session asks first',q.length===1&&/Return to the start page\?/.test(q[0])&&/release/.test(p.url()),q.join());
  for(const w of [320,390]){await p.setViewportSize({width:w,height:800});t(w+' pixels wide: no sideways scrolling',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));}
  await ctx.close();const o=await O();await o.p.locator('.collection-nav a').click();await o.p.waitForLoadState();t('without a session it opens the start page',/index\.html/.test(o.p.url())&&await o.p.locator('a[href*="expert.html"]').count()>0);await o.ctx.close();},
async pages(){
  const ctx=await b.newContext(),p=await ctx.newPage(),go=f=>p.goto(pathToFileURL(f).href),all=fs.readdirSync(PKG).filter(x=>/^Seed/.test(x)),coll=all.find(x=>/Collection$/.test(x)),only=all.find(x=>/-All$/.test(x));
  const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(d+'/'+e.name):[d+'/'+e.name]);
  for(const e of ['B2','B3','B4']){const R=`${PKG}/${DIR[e]}/release/`;
    await go(R+'recovery-card.html');let x=await text(p,'body');t(e+' card: worked example with both share kinds',/Public example/.test(x)&&x.includes(A0)&&x.includes(A1)&&x.includes('bc1qsqs4ja3sm84vhtc7k3palld0nwga7tf47azjsq')&&/shamir-mnemonic 0\.3\.0/.test(x));
    await go(R+'wallet-record.html');x=await text(p,'body');t(e+' record: share length, group shares and passphrase backup',/words in each share \(20 or 33\)/i.test(x)&&/SLIP39 shares needed in each group/i.test(x)&&/Separate passphrase backup exists/i.test(x));
    for(const g of ['recovery-card','wallet-record'])for(const format of ['A4','Letter']){await go(R+g+'.html');const n=((await p.pdf({format,printBackground:true})).toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length;t(`${e} ${g} ${format}: one page`,n===1,n);}
    await go(R+'wallet-record.html');t(e+' record: link to the start page, not printed',await p.locator('.collection-nav a').isVisible());await p.emulateMedia({media:'print'});t(e+' record: link hidden in print',!await p.locator('.collection-nav a').isVisible());await p.emulateMedia({media:null});}
  for(const f of all.flatMap(d=>walk(PKG+'/'+d))){const n=f.replace(PKG+'/','');
    if(/HISTORY\.txt$/.test(f))t(n+' says it is old',/^OLDER NOTES/.test(fs.readFileSync(f,'utf8')));
    if(!/\.html$/.test(f)||/Ethereum/.test(f))continue;const s=fs.readFileSync(f,'utf8'),main=/-(All|Collection)\/index\.html$/.test(f);
    if(!main){t(n+': no outside link',!/githubusercontent/.test(s));}
    if(/index\.html$/.test(f)){await go(f);t(n+': no "Open preview"',!/Open preview/.test(s));await go(f);await p.selectOption('#theme','dark');const h=await p.$$eval('a[href*="#slip39"]',a=>a.map(x=>x.getAttribute('href')));t(n+': SLIP39 link keeps the theme',h.length&&h.every(x=>/\?theme=dark#slip39$/.test(x)),h.join());}
    if(main){for(const [e,z] of [['B2','Classic'],['B3','Lite'],['B4','Pro']]){const b=fs.statSync(path.dirname(f)+`/${e}/${z}.zip`).size,m=(b/1e6).toFixed(2)+' MB';const l=[...s.matchAll(new RegExp(z+'\\.zip(?:</span><small class="web">| · )(\\d+\\.\\d\\d MB)','g'))].map(x=>x[1]);t(n+`: ${z} size label`,l.length===2&&l.every(x=>x===m),l.join()+' want '+m);}
      t(n+': one download link, Broadcaster 0.1.2',(s.match(/githubusercontent/g)||[]).length===1&&/[0-9a-f]{40}\/Ethereum-Broadcaster\/downloads\/Seed-Shifter-Broadcast-0\.1\.2\.zip/.test(s)&&!/Broadcast-0\.1\.1|v0\.1\.1/.test(s));
      for(const q of ['#guide a[href="#checksums"]','a[href="TESTS.txt"]']){const l=p.locator(q).first();await l.evaluate(x=>{for(let y=x;y;y=y.parentElement)if(y.tagName==='DETAILS')y.open=true;});const z=await l.boundingBox();t(n+': '+q+' is large enough to tap',z&&z.height>=24,z?.height);}}}
  await go(`${PKG}/${only}/B3/release/expert.html`);t('All: tool pages only link back',(await p.locator('.collection-nav a').allInnerTexts()).join()==='All editions');
  await go(`${PKG}/${coll}/B3/release/expert.html`);t('Collection: both local links',(await p.locator('.collection-nav a').allInnerTexts()).join()==='All editions,Broadcaster');const h=await p.locator('.collection-nav a').nth(1).getAttribute('href');await go(path.resolve(`${PKG}/${coll}/B3/release`,h));t('Collection: Broadcaster 0.1.2 opens',/v0\.1\.2/.test(await text(p,'footer')));await ctx.close();},
};
for(const k of part==='all'?Object.keys(F).filter(x=>x!=='pages'):[part])try{await F[k]()}catch(e){t(k+' stopped',false,e)}
save(`open/${process.env.TAG||'new'}_${part}_${ed}_${pg}.json`,T);console.log(part,ed||'',pg||'','passed',T.filter(x=>x.ok).length,'of',T.length);for(const x of T.filter(x=>!x.ok))console.log('  FAIL',x.n,'|',x.i);await b.close();if(T.some(x=>!x.ok))process.exitCode=1;
