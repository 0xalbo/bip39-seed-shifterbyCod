'use strict'
// Run with node compare.cjs [app-dir-or-expert.html] [new-output.json].
const start = require('./isolated.cjs')
const fs = require('node:fs')
const path = require('node:path')
const destination = path.join(__dirname,path.basename(process.argv[3] || 'comparison.json'))
if(!destination.endsWith('.json')||fs.existsSync(destination))throw Error('Choose a fresh JSON report name.')
async function run(){
 const {browser,page:p,events,source,engine,version} = await start()
 const facts={}
 const out={file:'B4/release/expert.html',sha256:source,engine,version,events,facts}
 const visible=s=>p.locator(s).isVisible()
 const options=s=>p.locator(s).evaluate(e=>[...e.options].map(x=>x.value))
 const open=async()=>{
   await p.click('#clear')
   await p.click('#create')
   if(await visible('#agree')){await p.check('#agree');await p.click('#enter')}
   await p.selectOption('#network','testnet')
   await p.check('#empty')
 }
 const startDice=async method=>{
   await p.selectOption('#method',method)
   await p.selectOption('#length','128')
   await p.check('#review')
   await p.click('#begin')
 }
 try{
   await open()
   facts.b4_250=await p.locator('header').evaluate(e=>e.textContent.includes('v2.5.0')&&e.textContent.includes('B4'))
   const methods=await options('#method')
   for(const k of ['device','physical','digital','hybrid','ian']) facts['create_'+k]=methods.includes(k)
   await p.selectOption('#method','physical')
   for(const [width,count] of [[128,55],[160,67],[192,80],[224,92],[256,105]]){
      await p.selectOption('#length',String(width))
      facts['supports_'+width*3/32+'_words']=await p.locator('#length').evaluate((e,w)=>e.selectedOptions[0].label.includes(w+' words'),width*3/32)
      facts['requires_'+count+'_rolls']=await p.locator('main').evaluate((e,n)=>e.textContent.includes('Use '+n+' private physical rolls'),count)
   }
   facts.rule_picker=await visible('#dice-rules')
   for(const k of ['seed','literal','ian'])facts['rule_'+k]=await visible('#rule-'+k)
   await startDice('physical')
   facts.file_import=await p.locator('#file').count()===1
   facts.review_both=await visible('#review-first')&&await visible('#review-second')
   const sample='123456'.repeat(9)+'1'
   if(facts.file_import){
     await p.locator('#file').setInputFiles({name:'practice.txt',mimeType:'text/plain',buffer:Buffer.from(sample)})
     await p.waitForFunction(()=>document.querySelector('#first')?.value.length>0)
     facts.import_55=await p.locator('#first').evaluate((e,s)=>e.value===s,sample)
   }
   await p.fill('#first',sample)
   facts.first_alone_enabled=await visible('#generate-first')&&await p.isEnabled('#generate-first')
   facts.repeat_warning=await visible('#dice-caution')
   await p.fill('#second',sample.slice(0,-1)+'3')
   facts.mismatch_button_disabled=await p.locator('button[id^="generate"]:enabled:visible').count()===0
   if(!facts.mismatch_button_disabled)await p.click('#generate')
   facts.mismatch_prevents_generation=!await visible('#reveal')&&await p.locator('main').evaluate(e=>e.textContent.includes('Entries differ'))
   await p.fill('#second',sample)
   facts.match_55_accepted=await p.isEnabled('#generate')
   await p.fill('#first',sample.slice(0,50))
   await p.fill('#second',sample.slice(0,50))
   facts.match_50_accepted=await p.isEnabled('#generate')
   await p.fill('#first',sample.slice(0,49))
   facts.short_mix_offer=await visible('#generate-mixed')
   facts.short_weak_warning=await visible('#weak-seed')
   await open()
   await startDice('digital')
   facts.custom_digital_batch=await visible('#add-count')
   await p.click('#clear')
   await p.click('#restore')
   const formats=await options('#inputMode')
   for(const k of ['words','hex','binary','dice'])facts['restore_'+k]=formats.includes(k)
   if(facts.restore_dice){
      await p.selectOption('#inputMode','dice')
      for(const k of ['seed','literal','ian'])facts['restore_dice_'+k]=(await options('#dice-source')).includes(k)
   }
   await p.click('#clear')
 }finally{await browser.close()}
 fs.writeFileSync(destination,JSON.stringify(out,null,2)+'\n',{flag:'wx'})
 console.log(out)
}
run().catch(e=>{console.error(e.name,e.stack.match(/compare\.cjs:\d+/)?.[0]);process.exitCode=1})
