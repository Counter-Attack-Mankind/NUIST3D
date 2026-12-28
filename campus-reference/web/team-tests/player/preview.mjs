import {chromium} from 'playwright-core'
import {mkdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const dir=process.env.RESULTS||'../.work/realism/preview'
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const page=await browser.newPage({viewport:{width:1440,height:900}})
const errors=[]
let glass
page.on('pageerror',e=>errors.push(String(e)))
page.on('console',m=>{
  if(m.text().startsWith('Parked glass '))glass=JSON.parse(m.text().slice(13))
  if(m.type()==='error'||/asset unavailable|shader error/i.test(m.text()))errors.push(m.text().slice(0,1400))
})
const wait=ms=>page.waitForTimeout(ms)
const shot=async name=>{
  const state=await page.evaluate(()=>({
    time:performance.now(),p:flight.p.toArray(),foot:walker.p.toArray(),stage:walker.umbrellaStage,
    grounded:walker.grounded,coverage:walker.coverage,open:walker.canopyOpen,near:camera.near,
    wet:climate.wetness,puddle:climate.puddleDepth,rate:climate.rainRate,
    active:walker.active,loaded:walker.student.loaded,mode:walker.mode,third:document.body.classList.contains('follow')
  }))
  console.log(name,state.stage,state.coverage,state.grounded)
  await page.screenshot({path:dir+'/'+name+'.jpg',quality:94})
  return state
}
try{
 await page.goto((process.env.CAMPUS_URL||'http://127.0.0.1:5182/')+'?pose=-424.7,2.5,146.9,-1.04719755,-.0733,0,0&weather=rain&time=8.166667&seed=19&quality=medium&noflash')
 await page.waitForSelector('#start:enabled',{timeout:120000})
 assert.equal(await page.getAttribute('#cycle','aria-pressed'),'false')
 await page.selectOption('#dayLength','600')
 assert(await page.evaluate(()=>climate.animate&&climate.daySeconds===600))
 await page.click('#cycle')
 await page.click('#start')
 await page.waitForSelector('main',{state:'hidden'})
 await page.keyboard.press('Tab')
 await page.waitForFunction(()=>walker.active)
 assert(await page.evaluate(()=>walker.student.ready))
 await page.addStyleTag({content:'#hud,header,footer,#radar,#aim,#pause,#notice{visibility:hidden!important}'})
 await page.evaluate(()=>{flight.pitch=-.12})
 await wait(650)
 const start=await shot('start')
 assert(!start.third&&start.near===.05&&start.loaded)
 await page.keyboard.press('u')
 await wait(710);await shot('push')
 await page.waitForFunction(()=>walker.umbrellaStage==='held')
 await shot('held')
 await page.evaluate(()=>flight.pitch=-1.2)
 await wait(200);await shot('idle')
 await page.keyboard.down('w')
 await wait(520);await shot('shoes')
 await page.keyboard.up('w')
 await page.evaluate(()=>flight.pitch=-1.46)
 await wait(220);await shot('down')
 await page.evaluate(()=>flight.pitch=-.2)
 await page.keyboard.press('c')
 await wait(230);await shot('third')
 assert.deepEqual(errors,[])
}finally{await browser.close()}
