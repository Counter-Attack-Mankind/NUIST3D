// Reproduce a busy GPU by delaying callbacks to ~6 fps. Keep the real
// browser clock, game code, 15 m spawn and the existing six-second deadline.
import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const version=process.argv[2]||'dev'
 const p=await browser.newPage({viewport:{width:960,height:540}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.addInitScript(()=>{
   const next=requestAnimationFrame.bind(window)
   window.requestAnimationFrame=fn=>next(t=>{
     if(!window.busy)return fn(t)
     setTimeout(()=>next(fn),146)
   })
 })
 await p.goto((version==='lite'?'http://127.0.0.1:5186/NUIST3D/':'http://localhost:5173/')+'?quality=low')
 await p.waitForSelector('#start:enabled',{timeout:90000})
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 await p.keyboard.press('c')
 await p.waitForTimeout(900)
 await p.evaluate(()=>{window.busy=true})
 await p.waitForTimeout(1400)
 const state=()=>p.evaluate(()=>({height:Number(document.querySelector('#height').textContent),fps:parseInt(document.querySelector('#fps').textContent),mode:document.querySelector('#mode').textContent}))
 const start=await state()
 assert(start.height>=14.8&&start.fps<=8)
 await p.keyboard.press('l')
 await p.waitForTimeout(6000)
 const end=await state()
 console.log(version,start,end)
 assert(end.height>=.47&&end.height<.6&&!end.mode.includes('降落'))
 assert.deepEqual(errors,[])
}finally{await browser.close()}
