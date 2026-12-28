import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync,writeFileSync} from 'node:fs'
const dir=process.env.RESULTS||'../.work/profile'
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--enable-precise-memory-info']})
const p=await browser.newPage({viewport:{width:1440,height:900}})
const errors=[]
let sample
p.on('pageerror',e=>errors.push(String(e)))
p.on('console',m=>{
 if(m.text().startsWith('Frame sample {'))sample=JSON.parse(m.text().slice(13))
 if(m.type()==='error')errors.push(m.text().slice(0,500))
})
try{
 await p.route(/\/src\/main\.ts(?:\?|$)/,async route=>{
   const response=await route.fetch()
   const body=(await response.text()).replace(/^\s*draw\(f, third, running .*$/m,
    '\nif(running)window.probe?.begin();$&\nif(running&&window.probe){window.auditFrames.push(probe.end());window.gpuFrames.push(...probe.poll())}')
   await route.fulfill({response,body})
 })
 await p.goto('http://localhost:5193/?target=120&adaptive=1&seed=19&weather=storm&time=8.166667&pose=-424.7,2.5,146.9,-1.0472,-.0733,0,0&measure&noflash')
 await p.waitForSelector('#start:enabled',{timeout:120000})
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 await p.waitForTimeout(850)
 const session=await p.context().newCDPSession(p)
 const events=[]
 session.on('Tracing.dataCollected',batch=>events.push(...batch.value))
 await session.send('Tracing.start',{categories:'devtools.timeline,cc,benchmark,viz,disabled-by-default-devtools.timeline.frame',transferMode:'ReportEvents'})
 const gpu=await p.evaluate(async()=>{
   const {FrameProbe}=await import('/src/renderperf/probe.ts')
   window.auditFrames=[];window.gpuFrames=[];window.probe=new FrameProbe(renderer,true)
   return probe.gpuAvailable
 })
 await p.waitForTimeout(3200)
 const traces=new Promise(r=>session.once('Tracing.tracingComplete',r))
 await session.send('Tracing.end')
 await traces
 const counts={}
 for(const e of events){
   if(/^(DroppedFrame|DrawFrame|SubmitCompositorFrame|FramePresented|Display::DrawAndSwap|BeginFrame|PipelineReporter)$/.test(e.name))counts[e.name]=(counts[e.name]||0)+1
 }
 writeFileSync(dir+'/trace.json',JSON.stringify(events.filter(e=>e.name in counts)))
 const profile=await p.evaluate(()=>{
   probe.dispose();delete window.probe
   return {auditFrames,gpuFrames}
 })
 const end=Date.now()+50000
 while(!sample&&Date.now()<end)await p.waitForTimeout(400)
 assert(sample?.durationMs>=30000)
 const quality=await p.evaluate(()=>({scale:budget.profile,adaptive:budget.adaptive}))
 assert(quality.adaptive)
 assert.deepEqual(errors,[])
 const median=xs=>xs.sort((a,b)=>a-b)[Math.floor(xs.length/2)]
 const summary={counts,gpu,samples:profile.auditFrames.length,gpuSamples:profile.gpuFrames.length,
   medianCPU:median(profile.auditFrames.map(f=>f.cpuSubmitMs)),medianGPU:median(profile.gpuFrames.map(f=>f.gpuMs)),
   quality,resizes:sample.resizes,fps:sample.averageFPS}
 console.log(summary)
 writeFileSync(dir+'/profile.json',JSON.stringify({summary,profile,sample,errors}))
}finally{await browser.close()}
