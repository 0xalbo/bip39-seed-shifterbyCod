const fs=require('node:fs')
const [branch,platform='chromium']=process.argv.slice(2)
const list=fs.readFileSync('shift/public.txt','utf8').trim().split('\n')
if(list.length!==2048)throw Error('Wordlist length')
require('./base.cjs')(async({p,go,totals})=>{
let rows=[]
for(let edition of ['B2','B3','B4'])for(let page of ['workbench','expert']){
let r={edition,page,tests:{}};rows.push(r)
let stage='open',check=(s,t)=>{stage=s;r.tests[s]=!!t}
try{
await go(branch+'/'+edition+'/release/'+page+'.html')
await p.click('#legacy')
const op=p.locator('.lg-options select').first(),base=p.locator('.lg-options select').last(),words=p.locator('.legacy textarea'),delta=p.locator('.lg-step input'),show=p.locator('.lg-actions button'),out=p.locator('#legacy-output')
const empty=async()=>!(await out.textContent()).trim()&&await show.getAttribute('aria-expanded')==='false'
await words.fill('zoo cat')
await p.getByText('English word lookup').click()
for(let b of [1,0,'']){
stage='list'+b
await base.selectOption(String(b))
let a=await p.locator('.lg-list').evaluate(e=>Array.from(e.children,v=>v.textContent.trim()))
check('list_'+(b===''?'words':b),a.length===2048&&list.every((w,i)=>a[i]===(b===''?w:(i+b)+' '+w)))}
await p.getByText('English word lookup').click()
let cases=[
['pos',1,'zoo cat abandon','+1'],['neg',0,'abandon, zoo; cat','-1'],['labelled','','1. zoo 2. cat 3. abandon','+10'],['one_end',1,'1 2048 287','+2049'],['zero_end',0,'0, 2047; 286','-2049'],['zero',1,'1 2048 287','0'],['identity',0,'0 2047 286','2048'],['min',1,'1 2048 287','-1000000000000'],['max',0,'0 2047 286','1000000000000']]
for(let operation of ['disguise','restore']){
await op.selectOption(operation)
for(let [name,b,v,d] of cases){
stage=operation+'_'+name
await base.selectOption(String(b));await words.fill(v);await delta.fill(d)
let ns=name==='pos'||name==='labelled'?[2047,286,0]:name==='neg'?[0,2047,286]:[0,2047,286]
if(!await show.isEnabled()){check(stage,false);continue}
await show.click()
let a=await out.locator('.lg-grid li').evaluateAll(es=>es.map(e=>[e.querySelector('small').textContent.split('/').pop().trim(),e.querySelector('strong').textContent.trim()]))
let disp=i=>list[i]+(b===''?'':' · '+(i+b))
check(stage,a.length===3&&ns.every((i,k)=>a[k][0]===disp(i)&&a[k][1]===disp(((i+Number(d)*(operation==='disguise'?1:-1))%2048+2048)%2048)))
await show.click()
check(stage+'_hide',await empty())
}}
await words.fill('zoo cat');await delta.fill('1')
for(let [key,f] of Object.entries({input:()=>words.fill('zoo'),operation:()=>op.selectOption('disguise'),numbering:()=>base.selectOption('1'),delta:()=>delta.fill('5'),key:()=>delta.press('Shift+ArrowDown'),button:()=>p.getByRole('button',{name:'Increase shift by one'}).click(),clear:()=>p.getByText('Clear input',{exact:true}).click()})){
stage='invalidate_'+key;await show.click();await f();check(stage,await empty());if(key==='key'||key==='button')check('step_'+key,Number(await delta.inputValue())===(key==='key'?-5:-4))}
check('after_clear',!await show.isEnabled()&&await words.inputValue()==='')
for(let [b,bad] of [[1,['0','2049','-1','1.5','cat 1','1. cat 3. zoo','nofoobar','cat '.repeat(25)]],[0,['-1','2048']],['',['1']]]){
await base.selectOption(String(b));for(let [j,s] of bad.entries()){await words.fill(s);check('bad_entry_'+b+'_'+j,!await show.isEnabled()&&await words.getAttribute('aria-invalid')==='true'&&await empty())}}
await words.fill('cat zoo')
for(let [j,v] of ['','+','-','1.5','1e2','1000000000001','-1000000000001'].entries()){
await delta.fill(v);
if(v===''){
r.blankField={ariaInvalid:await delta.getAttribute('aria-invalid'),required:await delta.evaluate(e=>e.required),prompt:(await p.locator('#legacy-direction').innerText()).startsWith('Enter a signed'),blocked:!await show.isEnabled(),empty:await empty()}
check('blank_delta',r.blankField.prompt&&r.blankField.blocked&&r.blankField.empty);continue
}
check('bad_delta_'+j,!await show.isEnabled()&&await delta.getAttribute('aria-invalid')==='true'&&await empty())}
stage='modal';await delta.fill('8');await show.click();await p.click('#hide')
const screen=p.locator('dialog[open]')
check('modal_hides',await screen.isVisible()&&!await out.isVisible())
await p.keyboard.press('Escape');check('modal_esc',await screen.isVisible());await p.getByText('Resume',{exact:true}).click()
check('resume',await empty()&&!await screen.isVisible()&&!await words.isVisible()&&await p.locator('#show-legacy-draft').isVisible()&&await words.inputValue()==='cat zoo')
await p.click('#hide');await screen.getByText('Clear session',{exact:true}).click();check('session_clear',await p.locator('#legacy').isVisible()&&await out.count()===0)
}catch(e){r.abort={stage,error:e.name}}
console.log(branch,page,edition,Object.keys(r.tests).length,Object.keys(r.tests).filter(t=>!r.tests[t]),r.abort||'')
fs.writeFileSync('shift/'+branch+'-'+platform+'.json',JSON.stringify({branch,totals,rows},null,2))
}
},platform)
