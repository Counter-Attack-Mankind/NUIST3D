import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync,readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [tag='before',quality='medium',ms='1800',count='1']=process.argv.slice(2)
const dir=process.env.RESULTS||'../.work/realism/'+tag
mkdirSync(dir,{recursive:true})
const base=process.env.CAMPUS_URL||'http://localhost:5193/'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--enable-precise-memory-info']})
const page=await browser.newPage({viewport:{width:1440,height:900}})
const errors=[],rows=[]
page.on('pageerror',e=>errors.push(String(e)))
page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,600))})
page.on('response',r=>{if(!r.ok()&&r.status()!==304)errors.push(r.url()+' '+r.status())})
try{
 await page.goto(base+'?pose=-424.7,2.5,146.9,-1.04719755,-0.07330383,0,0&time=8.166667&weather=storm&seed=19&noflash&quality='+quality)
 await page.waitForSelector('#start:enabled',{timeout:120000})
 await page.screenshot({path:dir+'/menu.jpg'})
 await page.click('#start')
 await page.waitForSelector('main',{state:'hidden'})
 const gpu=await page.evaluate(()=>{
   const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info')
   return [ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),gl.drawingBufferWidth,gl.drawingBufferHeight]
 })
 console.log(gpu)
 const positions=[
 ['hud',-424.7,2.5,146.9,-1.04719755,-.07330383,8.166667,'storm'],
 ['west',-755.49,1.76,309.136,-2.6086,.086,13,'sun'],
 ['hall',-762.3,4,-27.31,-1.686,-.16,18.5,'sun'],
 ['lake',-539.8,15,299,1.64,-.48,13,'sun'],
 ['high',-554,84,395,1.27,-.59,13,'sun'],
 ['lamps',-768,1.6,-17.6,-1.57,-.11,21,'rain',62],
 ['car',-416,1.65,-84.2,.80,-.19,22,'sun'],
 ['east',409.8,-8.35,-22.9,.74,-.19,22,'sun'],
 ['road1',-436.11705,4.40859,164.03078,-25.474,-.314,13,'sun'],
 ['road2',-348.38494,4.40859,121.20237,-25.61,-.678,13,'sun'],
 ['walk',-424.7,2.5,146.9,-1.0472,-.08,8.167,'storm'],
 ['down',-424.7,2.5,146.9,-1.0472,-1.15,8.167,'storm']]
 await page.addStyleTag({content:'#hud,header,footer,#radar,#aim,#pause,#notice{visibility:hidden!important}'})
 const subset=process.env.CASES?.split(',')
 for(let n=0;n<Number(count);n++)for(const pose of positions){
   const name=pose[0]
   if(subset&&!subset.includes(name))continue
   await page.evaluate(([name,x,y,z,yaw,pitch,hour,weather,fov=75])=>{
     climate.hour=hour;climate.weather=weather
     if(name!=='down'){
       if(walker.active)walker.fly()
       flight.reset();flight.p.set(x,y,z);flight.yaw=yaw
     }
     camera.fov=fov;camera.updateProjectionMatrix();flight.pitch=pitch
   },pose)
   if(name==='walk'){
     await page.keyboard.press('Tab')
     await page.waitForFunction(()=>walker.active)
     await page.evaluate(async()=>{if('ready' in walker.student)await walker.student.ready;flight.pitch=-.08})
     await page.waitForTimeout(280)
     if(await page.evaluate(()=>camera.position.distanceTo(flight.p)>.6))await page.keyboard.press('c')
     await page.waitForFunction(()=>camera.position.distanceTo(flight.p)<.02)
     await page.keyboard.press('u')
     await page.waitForFunction(()=>walker.umbrella&&(!('coverage' in walker)||walker.coverage>.99))
   }
   await page.waitForTimeout(750)
   const row=await page.evaluate(async ms=>{
     const step=()=>new Promise(r=>requestAnimationFrame(r)),times=[]
     const info=renderer.info,auto=info.autoReset
     info.autoReset=false
     let prev=await step(),first=prev,calls=0,tris=0
     info.reset()
     try{
       while(prev-first<ms){
         const t=await step()
         calls+=info.render.calls;tris+=info.render.triangles;info.reset()
         times.push(t-prev);prev=t
       }
     }finally{info.autoReset=auto}
     times.sort((a,b)=>a-b)
     const k=times.length,q=p=>times[Math.ceil(k*p)-1]
     return {frames:k,ms:prev-first,fps:1000*k/(prev-first),p50:q(.5),p95:q(.95),p99:q(.99),max:q(1),
       calls:Math.round(calls/k),triangles:Math.round(tris/k),...info.memory,heap:performance.memory?.usedJSHeapSize,
       pos:camera.position.toArray(),hour:climate.hour,weather:climate.weather,loaded:walker.student.loaded,coverage:walker.coverage}
   },Number(ms))
   assert(Math.hypot(row.pos[0]-pose[1],row.pos[2]-pose[3])<.55,'unexpected camera '+name)
   if(n===0)await page.screenshot({path:dir+'/'+name+'.jpg',quality:91})
   rows.push({name,n,...row})
   console.log(name,n,row.fps.toFixed(1),row.p95.toFixed(1),row.calls,row.triangles)
   writeFileSync(dir+'/performance.json',JSON.stringify({gpu,quality,rows,errors},null,2))
 }
 assert.deepEqual(errors,[])
}finally{console.log(errors);await browser.close()}
