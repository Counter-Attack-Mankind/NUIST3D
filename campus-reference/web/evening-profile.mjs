// Chrome timing in an unmodified game render loop. Use the same WebGL context to
// read counters at the end of each frame, with no canvas readback during sampling.
import {chromium} from 'playwright-core'
import {staged} from './staged.mjs'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [candidate='main',tag='profile',device='desk',steps='75']=process.argv.slice(2)
const folder='../.work/evening/'+tag+'/'
mkdirSync(folder,{recursive:true})
const {server,base}=await staged(candidate==='main'?null:candidate,'evening')
const mobile=device==='mobile'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--enable-precise-memory-info']})
const p=await browser.newPage(mobile?{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2}:{viewport:{width:1440,height:900}})
const errors=[]
p.on('pageerror',e=>errors.push(String(e)))
p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,255))})
try{
 const t0=performance.now()
 await p.goto(base+'/?'+(candidate==='lite'?'lite&':'')+'quality='+(mobile?'low':'medium'))
 await p.waitForSelector('#start:enabled',{timeout:140000})
 const load=performance.now()-t0
 if(mobile)await p.tap('#start')
 else await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 const gpu=await p.evaluate(()=>{
   const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info')
   return [ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),gl.drawingBufferWidth,gl.drawingBufferHeight]
 })
 console.log(gpu,load)
 const rows=[]
 for(const config of [
   ['north',13,'sun',-755.49,1.76,309.136,-2.6086,.086],
   ['halls',18.5,'sun',-762.3,4, -27.31,-1.686,-.16],
   ['lake',13,'sun',-539.8,15,299,1.64,-.48],
   ['campus',13,'sun',-554,84,395,1.27,-.59],
   ['route17',13,'sun','first'],
   ['route10',21,'rain','second'],
   ['bikes',6,'cloud','bike'],
   ['storm',17.5,'storm','scooter'],
   ['music',21,'sun','guitar']
 ]){
   const report=await p.evaluate(async({config,steps})=>{
     const [name,hour,weather,x,y,z,yaw,pitch]=config
     const {climate}=window
     const w=walker,f=flight,i=renderer.info
     climate.hour=hour;climate.weather=weather
     if(w.active)w.fly()
     f.reset()
     if(typeof x==='number'){
       f.p.set(x,y,z);f.yaw=yaw;f.pitch=pitch
     }else if(x==='first'||x==='second'){
       if(!w.start(x))throw Error(x)
       if(weather==='rain'&&!w.umbrella)w.toggleUmbrella()
     }else if(x==='guitar'){
       w.visit('lake');w.invite(true);w.play(true)
     }else{
       w.visit('meet')
       if(!w.mount(x,true))throw Error(x)
     }
     if(document.body.classList.contains('follow')!==w.active){
       document.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyC'}))
       document.dispatchEvent(new KeyboardEvent('keyup',{code:'KeyC'}))
     }
     const frame=()=>new Promise(r=>requestAnimationFrame(r))
     for(let n=0;n<19;n++)await frame()
     const begin=f.p.clone()
     let last=await frame(),ms=0
     const times=[],calls=[],tris=[]
     for(let n=0;n<steps;n++){
       const now=await frame()
       times.push(now-last);ms+=now-last;last=now
       calls.push(i.render.calls);tris.push(i.render.triangles)
     }
     const q=(arr,p=.5)=>arr.sort((a,b)=>a-b)[Math.min(arr.length-1,Math.floor(arr.length*p))]
     const fmt=x=>+x.toFixed(2)
     return {name,mode:w.mode,ms:fmt(ms/steps),p50:fmt(q(times)),p95:fmt(q(times,.95)),fps:fmt(1000*steps/ms),
       calls:q(calls),triangles:q(tris),heapMB:fmt(performance.memory.usedJSHeapSize/1e6),...i.memory,
       travel:fmt(begin.distanceTo(f.p)),height:fmt(f.altitude),rain:climate.drops,thunder:climate.thunder}
   },{config,steps:+steps})
   console.log(JSON.stringify(report))
   if(config[2]==='storm')assert(report.rain>0,'storm renderer not active')
   rows.push(report)
   await p.screenshot({path:folder+config[0]+'.jpg',quality:89})
 }
 writeFileSync(folder+'perf.json',JSON.stringify({candidate,gpu,load,steps,rows,errors},null,2))
 assert.deepEqual(errors,[])
 assert(rows.every(r=>r.calls>0&&r.triangles>0&&r.fps>0))
}finally{
 await browser.close()
 server?.close()
}
