'use strict'
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const {pathToFileURL} = require('node:url')
const pw = require('playwright')
const root = process.argv[2] || 'targets/Flexible-Dice'
const file = root.endsWith('.html') ? root : path.join(root, 'B4/release/expert.html')
const url = pathToFileURL(path.resolve(file)).href
const source = crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')
module.exports = async function openOffline(){
 const engine=process.env.ENGINE || 'chromium'
 const browser=await pw[engine].launch({headless:true})
 try {
   const context=await browser.newContext({offline:true,serviceWorkers:'block',permissions:[],acceptDownloads:false,reducedMotion:'reduce'})
   const events={network:0, websockets:0, otherRequests:0, pageErrors:0, dialogs:0, downloads:0, popups:0}
   await context.route('**/*', r=>{
     const u=r.request().url()
     if (u.split('#')[0]===url && r.request().isNavigationRequest()) return r.continue()
     if (/^(?:https?|wss?|ftp):/i.test(u)) events.network++
     else events.otherRequests++
     return r.abort()
   })
   await context.routeWebSocket(/.*/,ws=>{events.websockets++;ws.close()})
   const page=await context.newPage()
   page.on('pageerror',()=>events.pageErrors++)
   page.on('dialog',async d=>{ events.dialogs++; await d.dismiss() })
   page.on('download',async d=>{ events.downloads++; await d.cancel() })
   page.on('popup',async p=>{ events.popups++; await p.close() })
   page.on('request', r=>{if (/^(?:https?|wss?|ftp):/i.test(r.url())) events.network++})
   page.setDefaultTimeout(18000)
   await page.goto(url)
   return {browser,page,events,source,engine,version:browser.version()}
 } catch(e){await browser.close(); throw e}
}
