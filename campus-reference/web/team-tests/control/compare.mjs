// Golden-angle comparisons and a separate real-time movement recording. No timed run here.
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [tag,port='5193',options='',mode='all']=process.argv.slice(2)
const dir=(process.env.RESULTS||'../.work/realism')+'/'+tag
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const p=await browser.newPage({viewport:{width:1919,height:917}})
const errors=[],stats=[],meta=[]
p.on('pageerror',e=>errors.push(String(e)))
p.on('response',r=>{if(!r.ok()&&r.status()!==304)errors.push(r.url()+' '+r.status())})
p.on('console',m=>{
 if(m.type()==='error'||/GL_INVALID|feedback loop|shader error|violat.*sampler/i.test(m.text()))errors.push(m.text().slice(0,1900))
 if(/^(Parked glass|Surface finish|Frame sample|Vegetation|Close returns)/.test(m.text()))stats.push(m.text().slice(0,500))
})
const pose=[-424.7,2.5,146.9,-Math.PI/3,-4.2*Math.PI/180]
const shots=[
 ['sun',13,'sun',...pose],['cloud',13,'cloud',...pose],['rain',8+1/6,'storm',...pose],
 ['dusk',18.5,'sun',...pose],['night',21,'rain',...pose],
 ['west-near',13,'sun',-755.49,1.76,309.136,-2.6086,.086],
 ['west-entry',18.5,'sun',-762.3,4,-27.31,-1.686,-.16],
 ['west-air',13,'sun',-654,86,397,.62,-.98],
 ['west-night',21,'rain',-768,1.67,-17.6,-1.57,-.11],
 ['central-near',13,'sun',-424.7,1.7,146.9,-1.199,-.09],
 ['central-entry',13,'sun',-436.11705,4.40859,164.03078,-25.474,-.314],
 ['central-air',13,'sun',-242,82,144,-.036,-.77],
 ['central-night',21,'rain',-416,1.65,-84.2,.8,-.19],
 ['east-near',13,'sun',599.196,-8.227,-145.949,.14544,.16],
 ['east-entry',13,'sun',378,-7.95,-452,3.35,.02],
 ['east-air',13,'sun',611,76,-267,-2.93,-.81],
 ['east-night',21,'rain',409.8,-8.35,-22.9,.74,-.19],
 ['lake',13,'sun',-539.8,15,299,1.64,-.48],
 ['car',22,'sun',-416,1.65,-84.2,.80,-.19]]
try{
 await p.goto('http://localhost:'+port+'/?quality=medium&pose='+pose.join(',')+',0,0&weather=storm&seed=19&time=8.166667&noflash&'+options)
 await p.waitForSelector('#start:enabled',{timeout:110000})
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 await p.waitForTimeout(900)
 await p.screenshot({path:dir+'/reference.jpg',quality:94})
 await p.addStyleTag({content:'#hud,header,footer,#radar,#aim,#pause,#notice{visibility:hidden!important}'})
 await p.evaluate(()=>{
   const draw=renderer.render.bind(renderer)
   renderer.render=(s,c)=>{renderer.toneMappingExposure=.83;draw(s,c)}
 })
 for(const shot of shots){
   if(mode!=='all'&&mode!=='clip'&& !mode.split(',').includes(shot[0]))continue
   await p.evaluate(([,hour,weather,x,y,z,yaw,pitch])=>{
     flight.reset();flight.p.set(x,y,z);flight.yaw=yaw;flight.pitch=pitch
     climate.hour=hour;climate.weather=weather
     if('puddleDepth'in climate){
       climate.wetness=Math.sqrt(climate.rainRate)
       climate.puddleDepth=climate.rainRate*.82
     }
   },shot)
   await p.waitForTimeout(900)
   const row=await p.evaluate(()=>({pose:camera.position.toArray(),yaw:flight.yaw,pitch:flight.pitch,fov:camera.fov,
     weather:climate.weather,hour:climate.hour,drops:climate.drops,puddle:climate.puddleDepth,
     exposure:renderer.toneMappingExposure,size:[renderer.domElement.width,renderer.domElement.height],
     calls:renderer.info.render.calls,tris:renderer.info.render.triangles}))
   assert(Math.hypot(...row.pose.map((v,k)=>v-shot[3+k]))<.01)
   meta.push([shot[0],row])
   await p.screenshot({path:dir+'/'+shot[0]+'.jpg',quality:94})
   if(errors.length)break
 }
 if(mode==='clip'&&!errors.length){
   const movie=await p.evaluate(async()=>{
     climate.weather='sun';climate.hour=13
     const stream=renderer.domElement.captureStream(30)
     const bytes=[],rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:6800000})
     rec.ondataavailable=e=>bytes.push(e.data)
     const stop=new Promise(r=>rec.onstop=r)
     rec.start(400)
     const start=performance.now()
     for(;;){
       const t=(await new Promise(requestAnimationFrame)-start)/1000
       const a=Math.min(1,Math.max(0,(t-8)/10)),u=Math.min(1,Math.max(0,(t-18)/10))
       const s=a*a*(3-2*a)
       flight.p.set(-427+6*Math.sin(t*.6)+88*a+78*u,1.73+66*s,146-35*a-12*u)
       flight.yaw=-1.18+.28*Math.sin(.78*t);flight.pitch=-.08-.83*s
       if(t>=28)break
     }
     rec.stop();await stop
     stream.getTracks().forEach(x=>x.stop())
     window.recorded=new Uint8Array(await new Blob(bytes).arrayBuffer())
     return recorded.length
   })
   const parts=[]
   for(let start=0;start<movie;start+=48000)parts.push(Buffer.from(await p.evaluate(offset=>btoa(String.fromCharCode(...recorded.subarray(offset,offset+48000))),start),'base64'))
   writeFileSync(dir+'/trees-flight.webm',Buffer.concat(parts))
 }
 console.log(stats,errors.slice(0,2),meta.length)
 writeFileSync(dir+'/camera.json',JSON.stringify({meta,stats,errors},null,2))
 assert.equal(errors.length,0)
}finally{await browser.close()}
