import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const page=await browser.newPage({viewport:{width:1112,height:700}})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,260))})
 await page.goto('http://localhost:5173/?place=lake&weather=storm&time=night&quality=low')
 await page.waitForSelector('#start:enabled',{timeout:90000})
 assert.equal(await page.getAttribute('#cycle','aria-pressed'),'false')
 await page.click('#cycle')
 await page.click('#start')
 await page.waitForFunction(()=>climate.drops===1&&climate.hour>21&&audio.ctx.state==='running')
 await page.keyboard.press('u')
 await page.waitForFunction(()=>walker.umbrella&&walker.coverage>.75)
 await page.waitForFunction(()=>climate.thunder>0&&audio.thunder===climate.thunder,null,{timeout:18000})
 console.log(await page.evaluate(()=>({mode:walker.mode,time:climate.time,thunder:climate.thunder,rain:climate.drops,
    rainGain:audio.layers.get('rain').gain.value,guard:audio.layers.get('umbrella').gain.value})))
 await page.keyboard.press('Tab')
 await page.evaluate(()=>{flight.stop();flight.p.set(330,-8.51,-189.1);flight.pitch=0})
 await page.waitForFunction(()=>climate.cover&&climate.drops===0)
 await page.keyboard.press('Escape')
 await page.waitForFunction(()=>!document.querySelector('main').hidden&&audio.ctx.state==='suspended')
 await page.click('[data-sky="cloud"]')
 await page.click('[data-hour="6"]')
 assert.equal(await page.getAttribute('#cycle','aria-pressed'),'false')
 await page.click('#start')
 await page.waitForFunction(()=>!climate.wet&&climate.hour===6&&audio.ctx.state==='running')
 assert.deepEqual(errors,[])
 console.log('Storm, shelter, Web Audio suspend/resume and clock OK')
}finally{await browser.close()}
