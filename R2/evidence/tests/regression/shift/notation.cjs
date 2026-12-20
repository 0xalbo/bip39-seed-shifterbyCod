const fs=require('node:fs')
const branch=process.argv[2]
require('./base.cjs')(async({p,go,totals})=>{
let rows=[]
for(let edition of ['B2','B3','B4'])for(let page of ['workbench','expert']){
await go(branch+'/'+edition+'/release/'+page+'.html')
await p.click('#legacy');await p.fill('.legacy textarea','cat zoo')
const delta=p.locator('.lg-step input'),show=p.locator('.lg-actions button')
await p.locator('.lg-options select').first().selectOption('disguise')
await delta.fill('-10')
let row={edition,page,asciiAccepted:await show.isEnabled(),showsUnicode:(await p.locator('#legacy-direction').innerText()).includes('−10')}
await delta.fill('−10')
row.unicodeAccepted=await show.isEnabled()
row.unicodePrompts=(await p.locator('#legacy-direction').innerText()).startsWith('Enter a signed')
rows.push(row)
}
fs.writeFileSync('shift/'+branch+'-notation.json',JSON.stringify({branch,totals,rows},null,2))
console.log(branch,rows)
})
