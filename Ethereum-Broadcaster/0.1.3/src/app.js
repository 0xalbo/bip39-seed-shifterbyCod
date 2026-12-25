import {decode, InputError} from './decode.js';
import {importFile} from './import.js';
import {submit, networks} from './transport.js';

const el = id=>document.getElementById(id);
const txt = (id,value)=>el(id).textContent=value;
const on = (id,fn)=>el(id).addEventListener('click',fn);
const hide = (id,hidden=true)=>el(id).hidden=hidden;
const raw=el('raw'), confirmBox=el('confirm');
let active=null, pending=false, loading=false, revision=0, contacted=false, uncertain=false;
let copyRevision=0;
// While the network check runs: how to stop it, and why it was stopped.
let stopper=null, away=false;
// The confirmation ignores a click that was meant for the button before it.
let armed=false, arming=0;
// Transfers this page has already sent or tried to send. Only in memory.
const attempts=new Set();
// This example cannot be submitted. There are no serialized bytes.
const example=Object.freeze({
  chain:11155111,amount:'0.025',symbol:'ETH',type:'EIP-1559',contract:null,
  from:'0x'+'12ab'.repeat(10),to:'0x'+'34cd'.repeat(10),hash:'0x'+'ab34'.repeat(16),
  max:'0.00042',total:'0.02542',gas:'21000',fee:'20',tip:'1.5',nonce:'7'
});

// A clipboard operation may settle after a screen change or a newer request.
function invalidateCopy() {
  copyRevision++;
  txt('copyfeedback','');
}
function screen(step, title, description) {
  invalidateCopy();
  for (const [i,id] of ['start','details','outcome'].entries()) hide(id,step!==i);
  for (const [i,li] of [...document.querySelectorAll('.steps li')].entries()) {
    if (i===step) li.setAttribute('aria-current','step'); else li.removeAttribute('aria-current');
    li.classList.toggle('done',i<step);
    li.firstElementChild.textContent=i<step?'✓':String(i+1);
  }
  txt('title',title);
  txt('description',description);
  el('title').focus({preventScroll:true});
  window.scrollTo(0,0);
}
function feedback(msg='') {
  txt('feedback',msg);
  hide('feedback',!msg);
  raw.setAttribute('aria-invalid',String(!!msg));
}
function refresh() {
  revision++;
  loading=false;
  feedback();
  txt('hint',raw.value.length?'Ready for local review':'HEX / JSON');
  hide('clear',!raw.value);
  el('review').disabled=false;
  el('example').disabled=false;
}
function reset() {
  if(pending) return;
  active=null;
  uncertain=false;
  document.body.classList.remove('live');
  raw.value='';
  el('file').value=el('image').value='';
  el('checked').checked=false;
  el('keyword').value='';
  el('send').disabled=el('proceed').disabled=true;
  if(confirmBox.open) confirmBox.close();
  for(const id of ['amount','technical','summary','confirm-details','out-hash']) el(id).replaceChildren();
  for(const item of document.querySelectorAll('details')) item.open=false;
  refresh();
  screen(0,'Broadcast a transaction','Review a signed Ethereum transfer before sending it to the network.');
  txt('status',contacted?'New review · Previous requests cannot be undone':'Local review · No network requests since this page was opened');
}
function reject(e) {
  raw.value='';
  refresh();
  feedback(e instanceof InputError?e.message:'Could not read that export. Try the original signed hex.');
  raw.focus();
}
async function load(file,image) {
  if(!file || pending || active) return;
  raw.value='';
  refresh();
  const token=revision;
  loading=el('review').disabled=el('example').disabled=true;
  txt('hint','Reading locally…');
  hide('clear',false);
  try {
    const s=await importFile(file,image);
    if(token!==revision) return;
    const tx=decode(s);
    startReview(tx);
  } catch(e) { if (token===revision) reject(e); }
}
function list(id,pairs) {
  el(id).replaceChildren(...pairs.filter(([,v])=>v!=null).map(([k,v])=>{
    const entry=document.createElement('div'),key=document.createElement('dt'),value=document.createElement('dd');
    key.textContent=k; value.textContent=v; entry.append(key,value); return entry;
  }));
}
const units=t=>t.amount+' '+t.symbol;
const total=t=>t.total ? t.total+' ETH' : units(t)+' + '+t.max+' ETH';
function startReview(t) {
  if (pending || active) return;
  const demo=t===example, main=t.chain===1;
  active=t;
  raw.value='';
  refresh();
  el('checked').checked=false;
  el('proceed').disabled=true;
  document.body.classList.toggle('live',main);
  const net=networks[t.chain];
  screen(1,demo?'Review the example':'Review transaction',demo?
    'Practice with fictional values. This example cannot send anything.':
    'Compare the full addresses and hash with the original offline screen.');
  txt('mode',demo?'Simulation only':main?'Mainnet · Real funds':'Testnet · Real submission');
  txt('network',net.label);
  txt('amount',units(t));
  list('summary', [['From',t.from],['To',t.to],['Token contract',t.contract],
    ['Maximum fee',t.max+' ETH'],['Maximum total',total(t)],['Transaction hash',t.hash]]);
  list('technical', [['Chain ID',t.chain],['Type',t.type],['Nonce',t.nonce],['Gas limit',t.gas],
    [t.tip===null?'Gas price':'Max fee per gas',t.fee+' gwei'],['Priority fee cap',t.tip===null?null:t.tip+' gwei']]);
  txt('delivery', demo?'Practice review':'Before you submit');
  txt('risk', demo?'This example has no signature. Nothing leaves this page.':main?
    'This is Ethereum mainnet. Submission can spend real funds. This experimental tool has no independent approval for real funds.':
    'This is a real Sepolia submission. Use disposable test accounts only.');
  txt('route',demo?'With a signed transfer, check every detail against the offline original. An unexpected sender or hash means you should stop.':
    'Only after final confirmation, PublicNode will see your IP address and the signed transfer. It cannot undo a transfer.');
  hide('host',demo);txt('host',demo?'':net.host);
  txt('verify',demo?'I reviewed the example amount, addresses and hash.':'I compared the full hash, sender, recipient, network, amount and maximum fee with the offline original.');
  txt('proceed',demo?'Practice confirmation':'Continue to confirmation');
  hide('repeat',demo||!attempts.has(t.hash));
  txt('status',demo?'Simulation · No data sent':attempts.has(t.hash)?'Local review · This page already tried to send this transfer':'Local review · Nothing sent in this review');
}
function checkReady() {
  el('send').disabled=pending || !armed || !active || !el('checked').checked || !confirmBox.open ||
    (active.chain===1 && el('keyword').value!=='MAINNET');
}
function confirmReview() {
  if (!active || pending || !el('checked').checked || confirmBox.open) return;
  const t=active,demo=t===example,net=networks[t.chain];
  txt('confirm-title',demo?'Simulate submission?':'Submit to '+net.label+'?');
  txt('confirm-text',demo?'Practice only. This will show an example result without contacting a node.':
    'This sends the signed bytes to '+net.host+'. Anyone holding them can submit this transfer. You cannot recall them.');
  list('confirm-details',[['Amount',units(t)],['Recipient',t.to],['Max total',total(t)],['Hash',t.hash]]);
  el('keyword').value='';
  hide('mainlabel',t.chain!==1);
  txt('send',demo?'Simulate submission':t.chain===1?'Submit to mainnet':'Submit to Sepolia');
  armed=false;
  clearTimeout(arming);
  arming=setTimeout(()=>{armed=true;if(confirmBox.open) checkReady();},800);
  confirmBox.showModal();
  confirmBox.scrollTop=0;
  checkReady();
}
function finish(state,t) {
  const copy={
    demo:['Practice complete','Nothing was sent','This was a simulation. A real node would return a transaction hash. A matching hash alone does not confirm inclusion in a block.'],
    submitted:['Transaction submitted','Node returned the expected hash','Inclusion in a block is still pending or unknown. Check this hash independently on '+networks[t.chain].label+'. This page does not track confirmations.'],
    unknown:['Submission uncertain','Check the hash before doing anything else','The node did not return a matching receipt. This transfer may already be on '+networks[t.chain].label+'. Look up the original hash independently. Do not resend it automatically.'],
    blocked:['Network check failed','Signed bytes were not sent','The node was unavailable or reported a different network. Check connectivity, browser access and the signed network. No fallback provider was contacted.'],
    stopped:['Transfer not sent','Signed bytes were not sent',(away?'This page went to the background during the network check, so it stopped.':'You stopped during the network check.')+' The node saw only the network check. To try again, import the transfer'+(away?' and keep this page visible.':'.')]
  }[state];
  screen(2,copy[0],state==='demo'?'You can repeat the example any time.':networks[t.chain].label+' · '+units(t));
  txt('out-title',copy[1]);txt('out-copy',copy[2]);
  hide('hashbox',state==='demo');txt('out-hash',state==='demo'?'':t.hash);
  txt('status',state==='demo'?'Simulation · No network requests':state==='blocked'||state==='stopped'?'Network check only · Signed bytes not sent':'Submission attempt finished · This page does not retry');
  active=null;
  uncertain=state==='unknown';
  for(const id of ['amount','technical','summary','confirm-details']) el(id).replaceChildren();
  el('checked').checked=false;
  pending=false;
  hide('stop');
  hide('again',false);
}
function sendNote(msg='') {
  txt('sendnote',msg);
  hide('sendnote',!msg);
}
async function send() {
  checkReady();
  sendNote();
  if(el('send').disabled || window.top!==window.self) return;
  if(document.hidden) {
    sendNote('Nothing was sent. This page is in the background. Bring it to the front, then choose the button again.');
    return;
  }
  const t=active;
  pending=true;
  el('send').disabled=el('proceed').disabled=true;
  confirmBox.close();
  el('keyword').value='';
  if(t===example) { finish('demo',t); return; }
  hide('again');hide('hashbox',false);
  stopper=new AbortController();away=false;
  hide('stop',false);
  screen(2,'Submitting transaction',networks[t.chain].label+' · '+units(t));
  txt('out-title','Checking the network');
  txt('out-copy','Nothing signed has left yet. You can still stop. This also stops if the page goes to the background.');
  txt('out-hash',t.hash);
  txt('status','Network check in progress · Signed bytes not sent');
  contacted=true;
  const state=await submit(t,window.fetch.bind(window),()=>{
    if(document.hidden || stopper.signal.aborted) {away=document.hidden||away;return false;}
    // From here on nothing can stop it.
    attempts.add(t.hash);
    hide('stop');
    txt('out-title','Sending the signed transfer');
    txt('out-copy','This can no longer be stopped. Keep this page open. If the connection drops, check the hash before trying again.');
    txt('status','Signed transfer on its way');
    return true;
  },stopper.signal);
  finish(state,t);
}
function stopSending(background) {
  if(!pending || !stopper || stopper.signal.aborted || el('stop').hidden) return;
  away=background;
  stopper.abort();
}
function info(about) {
  hide('instructions',about);hide('limitations',!about);
  txt('guideTitle',about?'About this companion':'From offline to online');
  el('info').showModal();el('info').scrollTop=0;
}
if(window.top===window.self) {
  on('theme',()=>{
    const light=document.documentElement.dataset.theme!=='light';
    document.documentElement.dataset.theme=light?'light':'dark';
    el('theme-glyph').setAttribute('href',light?'#moon':'#sun');
    el('theme').title='Switch to '+(light?'dark':'light')+' theme';
    el('theme').setAttribute('aria-label',el('theme').title);
  });
  for (const id of ['help','formats']) on(id,()=>info(false));
  on('about',()=>info(true));
  for (const id of ['dismiss','gotit']) on(id,()=>el('info').close());
  for (const [trigger,id] of [['open','file'],['qr','image']]) {
    on(trigger,()=>{el(id).value='';el(id).click();});
    el(id).onchange=()=>{
      const file=el(id).files[0];el(id).value='';
      load(file,id==='image');
    };
  }
  raw.oninput=refresh;
  on('clear',()=>{raw.value='';refresh();raw.focus();});
  on('review',()=>{
    if(loading || pending || active) return;
    try{startReview(decode(raw.value));}catch(e){reject(e);}
  });
  on('example',()=>{if(!loading) startReview(example);});
  el('checked').onchange=()=>{el('proceed').disabled=!el('checked').checked||pending;};
  el('keyword').oninput=checkReady;
  on('edit',reset);on('proceed',confirmReview);on('stop',()=>stopSending(false));
  on('again',()=>{
    if(uncertain && !window.confirm('The outcome of this transfer is uncertain. Its hash is needed to check it. Remove it from this page?')) return;
    reset();
  });
  on('cancel',()=>confirmBox.close());on('send',send);
  confirmBox.onclose=()=>{armed=false;clearTimeout(arming);sendNote();el('keyword').value='';el('send').disabled=true;};
  on('copyhash',async()=>{
    const hash=el('out-hash').textContent;
    if(!hash || el('outcome').hidden || el('hashbox').hidden) return;
    invalidateCopy();
    const token=copyRevision;
    let message;
    try { await navigator.clipboard.writeText(hash); message='Hash copied.'; }
    catch { message='Select the full hash above and copy it manually.'; }
    if(token===copyRevision && hash===el('out-hash').textContent) txt('copyfeedback',message);
  });
  // The browser asks before the page and the hash are lost. Nothing is stored or sent again.
  addEventListener('beforeunload',e=>{if(pending || uncertain) {e.preventDefault();e.returnValue=true;}});
  document.addEventListener('visibilitychange',()=>{if(document.hidden) stopSending(true);});
  addEventListener('pagehide',()=>{if(pending) stopSending(true); else reset();});
  addEventListener('pageshow',e=>{if(e.persisted && !pending) reset();});
  hide('load-error');reset();
}
