import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const dir=process.env.RESULTS||'../.work/realism/joint'
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const page=await browser.newPage({viewport:{width:1440,height:900}})
const errors=[],frames=[]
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
  frames.push({name,...state})
  await page.screenshot({path:dir+'/'+name+'.jpg',quality:94})
  return state
}
try{
 await page.goto((process.env.CAMPUS_URL||'http://localhost:5193/')+'?pose=-424.7,2.5,146.9,-1.04719755,-.0733,0,0&weather=rain&time=8.166667&seed=19&quality=medium&noflash')
 await page.waitForSelector('#start:enabled',{timeout:120000})
 assert.equal(glass?.changed,111)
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
 await page.evaluate(()=>{
   const stream=renderer.domElement.captureStream(30)
   window.chunks=[]
   window.rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:7200000})
   rec.ondataavailable=e=>chunks.push(e.data)
   rec.start(500)
 })
 await page.keyboard.press('u')
 await wait(695);await shot('push')
 await page.waitForFunction(()=>walker.umbrellaStage==='held')
 assert.equal((await shot('held')).coverage,1)
 await page.keyboard.down('w')
 await page.evaluate(()=>flight.pitch=-1.2)
 await wait(520);await shot('shoes')
 await page.evaluate(()=>flight.pitch=-.55)
 await page.keyboard.down('Shift')
 await wait(420)
 await page.evaluate(()=>{
   window.arc=[]
   const t=performance.now()
   function sample(){
     arc.push([performance.now()-t,walker.p.y,walker.grounded])
     if(performance.now()-t<1100)requestAnimationFrame(sample)
   }
   sample()
 })
 await page.keyboard.down('Space')
 await wait(183);await shot('jump')
 await wait(1000);await page.keyboard.up('Space')
 await page.keyboard.up('Shift');await page.keyboard.up('w')
 const arc=await page.evaluate(()=>arc)
 const height=Math.max(...arc.map(s=>s[1]))-arc[0][1]
 console.log('jump height',height)
 assert(height>.26&&height<.42&&arc.at(-1)[2])
 assert.equal(arc.filter((s,i)=>i>0&&arc[i-1][2]&&!s[2]).length,1)
 await page.evaluate(()=>flight.pitch=-.08)
 await page.keyboard.press('u');await page.waitForFunction(()=>walker.umbrellaStage==='pull'&&walker.canopyOpen<.8)
 const partial=await shot('closing')
 await page.keyboard.press('u')
 await page.waitForFunction(()=>walker.umbrellaStage==='held')
 assert(partial.open>0&&partial.open<1)
 await page.keyboard.press('u')
 await page.waitForFunction(()=>walker.umbrellaStage==='stowed')
 assert.equal((await shot('closed')).coverage,0)
 await page.keyboard.press('c');await wait(240)
 await page.keyboard.press('Tab');await wait(250)
 assert.equal((await shot('fly')).near,.12)
 await page.keyboard.press('Tab');await wait(250)
 assert((await shot('preference')).third)
 await page.keyboard.press('Tab')
 await page.evaluate(()=>{climate.weather='sun';climate.hour=22;flight.pitch=-.18})
 await wait(300)
 assert(await page.evaluate(()=>climate.rainRate===0&&climate.wetness>.7&&climate.puddleDepth>0))
 for(const [name,duration] of [['windows',2700],['car',5800],['lamps',6600]]){
   await page.evaluate(async({name,duration})=>{
     const start=performance.now()
     flight.stop()
     while(true){
       const u=Math.min(1,(performance.now()-start)/duration)
       if(name==='windows'){
         flight.p.set(-762.3+3*u,4,-27.31)
         flight.yaw=-1.686;flight.pitch=-.16
       }else if(name==='car'){
         const a=u*2*Math.PI
         flight.p.set(-420+4.6*Math.sin(a),1.65,-88.012+4.6*Math.cos(a))
         flight.yaw=a;flight.pitch=-.19
       }else{
         flight.p.set(-757.726,1.7,67+32*(1+Math.cos(u*2*Math.PI))*.5)
         flight.yaw=0;flight.pitch=.01
       }
       if(u>=1)break
       await new Promise(r=>requestAnimationFrame(r))
     }
   },{name,duration})
   await shot(name)
 }
 const download=page.waitForEvent('download')
 await page.evaluate(async()=>{
   await new Promise(resolve=>{rec.onstop=resolve;rec.stop()})
   const link=document.createElement('a')
   link.href=URL.createObjectURL(new Blob(chunks,{type:'video/webm'}))
   link.download='walk.webm'
   link.click()
 })
 await (await download).saveAs(dir+'/walk.webm')
 writeFileSync(dir+'/jump.json',JSON.stringify(arc))
 assert.deepEqual(errors,[])
}finally{
 console.log({glass,errors})
 writeFileSync(dir+'/joint.json',JSON.stringify({glass,frames,errors},null,2))
 await browser.close()
}
