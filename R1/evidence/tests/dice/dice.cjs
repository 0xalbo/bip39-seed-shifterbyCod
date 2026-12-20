'use strict'
// Run with node dice.cjs [app-dir-or-expert.html] [new-output.json].
// The fixture consists of invented patterns. Only pass/fail data and public metadata
// leave the page. No clipboard, camera, device, external service, or key controls.
const start = require('./isolated.cjs')
const fs = require('node:fs')
const path = require('node:path')
const destination = path.join(__dirname, path.basename(process.argv[3] || 'dice.json'))
if (!destination.endsWith('.json') || fs.existsSync(destination)) throw Error('Choose a fresh JSON report name.')
const data = {checks:{}, observations:{}, unfinished:[]}
const record=(name,ok)=>{if(typeof ok!=='boolean'||name in data.checks)throw Error('record');data.checks[name]=ok}
const see=(name,ok)=>{if(typeof ok!=='boolean'||name in data.observations)throw Error('observe');data.observations[name]=ok}
const repeat = n => '123456'.repeat(Math.ceil(n/6)).slice(0,n)
const spaced = digits=>digits.match(/.{1,7}/g).join(' \t')
const words = bits=>bits * 3/32
const label = key=>({seed:'Seed Shifter',literal:'SeedSigner / COLDCARD',ian:'Ian Coleman'})[key]
const target = bits=>({128:50,160:62,192:75,224:87,256:100})[bits]
const widths = [128,160,192,224,256]
const tests = []
function testcase(id,body){tests.push([id,body])}
async function run(){
 const {browser,page:p,events,source,engine,version} = await start()
 Object.assign(data,{file:'B4/release/expert.html',sha256:source,engine,version,events})
 const loc = selector=>p.locator(selector)
 const click = selector=>loc(selector).click()
 const set = (selector,value)=>loc(selector).fill(value)
 const check = selector=>loc(selector).check()
 const choose = (selector,value)=>loc(selector).selectOption(String(value))
 const is = selector=>loc(selector).isVisible()
 const enabled = async selector=>await is(selector)&&await loc(selector).isEnabled()
 const includes = async(selector,s)=>await is(selector)&&(await loc(selector).textContent()).includes(s)
 const val = (selector,value)=>loc(selector).evaluate((el,v)=>el.value===v,value)
 const masked = selector=>loc(selector).evaluate(el=>el.type==='password')
 const options = selector=>loc(selector).evaluate(e=>[...e.options].map(x=>x.value))
 const canGenerate = ()=>loc('[id^="generate"]:enabled:visible').count()
 const clickButton = name=>p.getByRole('button',{name,exact:true}).click()
 const home = async id=>{
   await click('#clear')
   await click('#'+id)
   if(await is('#agree')){await check('#agree');await click('#enter')}
   await choose('#network','testnet')
   await check('#empty')
 }
 const create = async(bits,method,key)=>{
   await home('create')
   await choose('#length',bits)
   await choose('#method',method)
   if(key)await check('#rule-'+key)
 }
 const begin = async()=>{await check('#review');await click('#begin')}
 const physical = async(bits=128,key='seed')=>{await create(bits,'physical',key);await begin()}
 const restore = async(bits,key)=>{
   await home('restore')
   await choose('#inputMode','dice')
   await choose('#dice-length',bits)
   if(key)await choose('#dice-source',key)
 }
 const verify = async()=>{
   await click('#derive')
   await loc('#dice-result').waitFor({timeout:10000})
 }
 const reject = async(text)=>{
   await click('#derive')
   await loc('.fault').waitFor()
   return await includes('.fault',text)&&!(await is('#dice-result'))&&!(await is('#reveal'))
 }
 const duration = async()=>{await click('#hide');await loc('dialog[open]').waitFor()}
 const uploaded = async(buffer,name='practice.txt')=>{
   await loc('#file').setInputFiles({name,mimeType:'text/plain',buffer})
 }
 // Keep the phrase inside a temporary browser closure. Return a boolean only.
 const saveExample = async(n,id)=>{
   await click('#reveal')
   record(id+'.word_count',await loc('#phrase').evaluate((e,count)=>e.textContent.trim().split(/\s+/).length===count,n))
   const h=await p.evaluateHandle(()=>{
     const original=document.querySelector('#phrase').textContent
     return ()=>original===document.querySelector('#phrase')?.textContent
   })
   await click('#reveal')
   return h
 }
 const sameExample = async h=>{
   await click('#reveal')
   const ok=await h.evaluate(matches=>matches())
   await click('#reveal')
   return ok
 }
 testcase('D01',async()=>{
   await create(128,'physical','literal')
   record('D01.lengths',(await options('#length')).map(Number).sort().join()===widths.join())
   record('D01.methods',(await options('#method')).sort().join()==='device,digital,hybrid,ian,physical')
   for(const b of widths){
     await choose('#length',b)
     const supported=[128,256].includes(b)
     const id='D01.'+words(b)
     record(id+'.literal_only_12_24',await loc('#rule-literal').isEnabled()===supported)
     record(id+'.launch_only_supported',await loc('#begin').isEnabled()===supported)
     record(id+'.label',await includes('#rule-note',supported?'at least '+target(b)+' fair':'Choose another method'))
   }
   await choose('#length',160)
   await check('#rule-seed')
   record('D01.other_selection_unblocks',await enabled('#begin'))
   await check('#review')
   await check('#rule-ian')
   record('D01.reconfirms_after_change',!(await loc('#review').isChecked()))
   await choose('#method','digital')
   record('D01.digital_same_methods',await is('#rule-seed')&&await is('#rule-ian')&&!(await enabled('#rule-literal')))
 })
 testcase('D02',async()=>{
   await physical()
   record('D02.empty_cannot_generate',await canGenerate()===0)
   await set('#first',repeat(12))
   record('D02.pattern_warned',await includes('#dice-caution','Unusual dice pattern'))
   record('D02.short_12',await includes('#weak-seed','at least 38 rolls')&&await enabled('#generate-mixed')&&await canGenerate()===1)
   await set('#second',repeat(11)+'1')
   record('D02.short_mismatch',await includes('#roll-count','Entries differ')&&await canGenerate()===0)
   await set('#first',repeat(62))
   record('D02.first_edit_clears_second',await val('#second','')&&await enabled('#generate-first')&&await canGenerate()===1)
   await set('#second',repeat(20))
   record('D02.partial_second',await includes('#roll-count','20 in second entry')&&await canGenerate()===0)
   await set('#second',repeat(61)+'1')
   record('D02.full_mismatch',await includes('#roll-count','Entries differ')&&await canGenerate()===0)
   await set('#second',spaced(repeat(62)))
   record('D02.whitespace',await enabled('#generate')&&await canGenerate()===1&&await includes('#roll-count','62 confirmed'))
   await check('#rule-ian')
   record('D02.switch_retains_entries',await val('#first',repeat(62))&&await val('#second',spaced(repeat(62)))&&await enabled('#generate'))
   await click('#review-first')
   record('D02.review_asks',await is('#keep-second')&&await is('#discard-second')&&await masked('#first'))
   await click('#keep-second')
   record('D02.keep_second',await val('#second',spaced(repeat(62)))&&await enabled('#generate'))
   await click('#review-second')
   record('D02.review_second',await is('#dice-review-panel')&&await masked('#first')&&await masked('#second'))
   await duration()
   record('D02.hide',!await is('#second')&&!await is('#dice-review-panel'))
   await clickButton('Resume')
   record('D02.resume_masks_inputs',!await is('#dice-review-panel')&&await masked('#first')&&await masked('#second')&&await val('#second',spaced(repeat(62))))
   await click('#review-first')
   await click('#discard-second')
   record('D02.confirmed_discard',await val('#second','')&&await is('#dice-review-panel')&&await enabled('#generate-first'))
   await duration()
   await clickButton('Resume')
   record('D02.resume_masks_review_first',await masked('#first')&&!await is('#dice-review-panel'))
   await set('#first',repeat(62)+'7')
   record('D02.invalid_first',await is('.fault')&&await canGenerate()===0)
   await set('#first',repeat(62))
   await set('#second',repeat(62)+'0')
   record('D02.invalid_second',await is('.fault')&&await canGenerate()===0)
   await duration()
   await click('dialog[open] button:last-child')
   record('D02.clear_from_hide',await is('#create')&&!await is('#first'))
   await physical()
   record('D02.new_form_empty',await val('#first','')&&await val('#second','')&&await canGenerate()===0)
 })
 testcase('D03',async()=>{
   await physical(128,'literal')
   const digits=repeat(57)
   await set('#first',digits);await set('#second',digits)
   await uploaded(Buffer.from(' \r\n'+spaced(digits)+'\n\r'),'Practice.TXT')
   await p.waitForFunction(n=>document.querySelector('#first').value.length===n,digits.length)
   await p.waitForFunction(()=>document.querySelector('#roll-import-status').hidden && !document.querySelector('#second').value)
   record('D03.txt_normalized',await val('#first',digits)&&await val('#second','')&&await val('#file','')&&await enabled('#generate-first'))
   for(const [id,buf,name] of [
      ['wrong_extension',Buffer.from(digits),'practice.csv'],['empty',Buffer.alloc(0)],
      ['oversize',Buffer.alloc(1048577,49)],['whitespace',Buffer.from(' \t \r\n')],
      ['zero',Buffer.from(digits+'0')],['seven',Buffer.from('7'+digits)],['letters',Buffer.from(digits+'test')],
      ['comma',Buffer.from('12,34')],['unicode_digits',Buffer.from('１２３')],['non_breaking_space',Buffer.from('1\u00a02')],['malformed_utf8',Buffer.from([255,49,50])]
   ]){
      await set('#first',digits)
      await uploaded(buf,name)
      await loc('.fault').waitFor()
      record('D03.reject_'+id,await val('#first',digits)&&await val('#second','')&&await val('#file','')&&await canGenerate()===0)
   }
   await set('#first',digits)
   await uploaded(Buffer.from('\ufeff'+digits))
   await p.waitForFunction(()=>document.querySelector('#roll-import-status').hidden)
   record('D03.utf8_bom_accepted',!await is('.fault')&&await val('#first',digits)&&await enabled('#generate-first'))
   await uploaded(Buffer.from(digits+' '.repeat(1048576-digits.length)))
   await p.waitForFunction(n=>document.querySelector('#first').value.length===n,digits.length)
   await p.waitForFunction(()=>document.querySelector('#roll-import-status').hidden)
   record('D03.exact_mib',await val('#first',digits)&&await enabled('#generate-first'))
 })
 testcase('D04',async()=>{
   await restore(128)
   record('D04.lengths',(await options('#dice-length')).map(Number).join()===widths.join())
   record('D04.methods',(await options('#dice-source')).join()===",seed,literal,ian")
   await set('#dice-faces',repeat(55))
   record('D04.requires_method',await reject('Choose the original dice method'))
   await choose('#dice-source','seed')
   await set('#dice-faces','')
   record('D04.empty',await reject('complete roll record'))
   await set('#dice-faces',repeat(49))
   record('D04.native_short',await reject('too short'))
   await set('#dice-faces','6'.repeat(50))
   record('D04.native_rejected',await reject('Rejected by the original'))
   await choose('#dice-source','literal')
   for(const b of [160,192,224]){
     await choose('#dice-length',b)
     record('D04.literal_unsupported_'+words(b),await reject('choose 12 or 24 words'))
   }
   for(const [b,n] of [[128,49],[256,98]]){
     await choose('#dice-length',b)
     await set('#dice-faces',repeat(n))
     record('D04.literal_short_'+words(b),await reject('at least '+(n+1)))
   }
   await choose('#dice-source','ian')
   await set('#dice-faces','12340')
   record('D04.invalid',await includes('#dice-count','Invalid entry')&&await reject('Use only the original faces'))
   await set('#dice-faces',spaced(repeat(6)))
   record('D04.ian_short',await includes('#dice-warning','Possible weak seed')&&await masked('#dice-faces'))
   await click('#dice-show')
   record('D04.show_rolls',!await masked('#dice-faces'))
   await duration();await clickButton('Resume')
   record('D04.resume_masks',await masked('#dice-faces')&&await val('#dice-faces',spaced(repeat(6))))
   await verify()
   record('D04.ian_replay_warns',await includes('#dice-result','Possible weak seed')&&await includes('#dice-result','6 rolls · 24 words'))
   await choose('#dice-source','literal')
   record('D04.change_invalidates',!await is('#dice-result')&&!await is('#reveal'))
   await choose('#inputMode','words')
   await choose('#inputMode','dice')
   record('D04.format_reset',await val('#dice-faces','')&&await val('#dice-source','')&&await val('#dice-length','128'))
 })
 testcase('D05',async()=>{
   await physical()
   await set('#first',repeat(49))
   await set('#second',repeat(49))
   record('D05.mix_only',await enabled('#generate-mixed')&&await canGenerate()===1&&await includes('#weak-seed','at least 1 roll'))
   await click('#generate-mixed')
   record('D05.mix_warns',await includes('#weak-result','Fresh device randomness was added')&&await includes('#rule-result','cannot be replayed'))
   await click('#reveal');await duration()
   record('D05.hides_words',!await is('#phrase'))
   await clickButton('Resume')
   record('D05.resume_keeps_words_hidden',!await is('#phrase'))
   await clickButton('Clear & rehearse recovery')
   record('D05.shortcut_dice_option_present',(await options('#inputMode')).includes('dice'))
   record('D05.shortcut_empty',await val('#words','')&&!await is('#phrase'))
   await physical()
   await set('#first','6'.repeat(50))
   await click('#generate-first')
   record('D05.rejected_batch',await includes('main','Batch rejected')&&!await is('#reveal'))
 })
 testcase('D06',async()=>{
   await create(128,'digital','ian');await begin()
   for(const v of ['0','10001','-1','1.5','1e2','']){
      await set('#add-count',v)
      await click('#batch')
      record('D06.batch_invalid_'+(v||'blank'),await is('.fault')&&await includes('#roll-count','0 rolls')&&await canGenerate()===0)
   }
   await click('#roll-once')
   record('D06.digital_single',await includes('#roll-count','1 roll')&&await enabled('#generate-mixed')&&await is('#weak-seed'))
   await set('#add-count','49');await click('#batch')
   record('D06.digital_append',await includes('#roll-count','50 rolls')&&await enabled('#generate')&&!await is('#weak-seed'))
   await check('#rule-literal')
   record('D06.digital_switch',await includes('#roll-count','50 rolls')&&await enabled('#generate'))
   await click('#generate')
   record('D06.digital_generated',await includes('#rule-result','Digital dice · 50 rolls')&&await includes('#rule-result',label('literal'))&&!await is('#single-result'))
 })
 for(const [bits,key,count] of [
    ...widths.map(b=>[b,'seed',target(b)]),
    ...widths.map((b,i)=>[b,'seed',[55,67,80,92,105][i]]),
    ...widths.map(b=>[b,'ian',target(b)]),
    [128,'literal',50],[256,'literal',99],[256,'literal',100],[256,'ian',143],[128,'seed',141]
 ]){
   const n=words(bits),id='D07.'+key+'.'+n+'.'+count
   testcase(id,async()=>{
      const sample=repeat(count)
      await physical(bits,key)
      await set('#first',sample)
      const solo=key==='literal'&&count===99
      if(!solo)await set('#second',spaced(sample))
      const weak=count<target(bits)
      record(id+'.weak_input',await is('#weak-seed')===weak)
      await click(solo?'#generate-first':'#generate')
      record(id+'.create_label',await includes('#rule-result',label(key))&&await includes('#rule-result',n+' words')&&await includes('#rule-result',count+' rolls'))
      record(id+'.weak_output',await is('#weak-result')===weak)
      record(id+'.single_warning',await is('#single-result')===solo)
      if(key==='ian')record(id+'.keystone_label',await includes('#rule-result','Keystone3')===[12,24].includes(n))
      const memory=await saveExample(n,id)
      try{
        await restore(bits,key)
        await set('#dice-faces',spaced(sample))
        await verify()
        record(id+'.restore_label',await includes('#dice-result',label(key))&&await includes('#dice-result',n+' words')&&await includes('#dice-result',count+' rolls'))
        record(id+'.same_words',await sameExample(memory))
        if(weak)record('D07.literal_99_replay_warns',await includes('#dice-result','WEAK'))
        if(key==='ian'&&bits===128){
           await choose('#dice-source','literal')
           await verify()
           record(id+'.wrong_method_differs',!await sameExample(memory))
           await create(bits,'ian')
           await set('#dice-faces',sample)
           await begin()
           record(id+'.ian_create_replay',await sameExample(memory))
        }
      }finally{await memory.dispose()}
   })
 }
 try{
   for(const [id,body] of tests){
     try{await body()}
     catch(e){
       data.unfinished.push({id,error:e.name,at:e.stack.match(/dice\.cjs:\d+/)?.[0]})
       await p.reload()
     }
   }
   await click('#clear')
 }finally{await browser.close()}
 record('D08.no_external_or_unexpected_events',Object.values(events).every(v=>v===0))
 data.passed = Object.values(data.checks).filter(Boolean).length
 data.failed = Object.keys(data.checks).filter(id=>!data.checks[id])
 fs.writeFileSync(destination,JSON.stringify(data,null,2)+'\n',{flag:'wx'})
 console.log({passed:data.passed,failed:data.failed,observations:data.observations,unfinished:data.unfinished,events})
 if(data.failed.length||data.unfinished.length) process.exitCode=1
}
run().catch(e=>{console.error(e.name,e.stack.match(/dice\.cjs:\d+/)?.[0]);process.exitCode=1})
