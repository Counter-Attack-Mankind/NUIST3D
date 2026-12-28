import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
const p=await browser.newPage({viewport:{width:1920,height:1080}})
p.on('pageerror',console.error)
p.on('console',m=>console.log(m.text().slice(0,220)))
await p.goto('http://localhost:5173/')
await p.waitForSelector('#start:enabled',{timeout:90000})
console.log(await p.evaluate(()=>{
 const gl=renderer.getContext()
 const ext=gl.getExtension('WEBGL_debug_renderer_info')
 const f=flight
 const test=[]
 for(const [key,n] of [['KeyW',700],['KeyE',2600],['KeyQ',3000]]){
   for(let i=0;i<n;i++)f.update(1/60,new Set([key]))
   test.push(f.p.toArray())
   f.reset()
 }
 return [gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),test,renderer.info.render,renderer.info.memory,performance.memory?.usedJSHeapSize]
}))
await p.click('#start')
await p.waitForSelector('main',{state:'hidden',timeout:5000})
await p.keyboard.down('w')
await p.waitForTimeout(1400)
await p.keyboard.up('w')
assert(await p.evaluate(()=>flight.p.z<73))
await p.keyboard.press('c')
await p.waitForTimeout(1200)
console.log(await p.locator('footer').innerText())
await p.screenshot({path:'../.work/flight.jpg'})
await p.keyboard.press('r')
await p.keyboard.press('l')
await p.waitForTimeout(6000)
console.log(await p.locator('footer').innerText())
assert(await p.evaluate(()=>flight.altitude<.6&&!flight.landing))
for(const [x,z,h] of [[-780,280,55],[-247,73,120],[650,-100,70]]){
 await p.evaluate(([x,z,h])=>{
   flight.p.set(x,flight.world.ground(x,z)+h,z)
   flight.pitch=-.48
 },[x,z,h])
 await p.waitForTimeout(2000)
 console.log(x,z,h,await p.locator('footer').innerText(),await p.evaluate(()=>renderer.info.render))
 await p.screenshot({path:'../.work/area'+x+'.jpg'})
}
await p.keyboard.press('Escape')
await p.waitForSelector('main',{timeout:4000})
}finally{await browser.close()}
