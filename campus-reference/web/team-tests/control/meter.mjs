// Run against the local Vite app. Intercept the served module, never edit the baseline.
import {chromium} from 'playwright-core'
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
import assert from 'node:assert/strict'
const [tag,port='5193',target='60',count='3',cases='route17,route10,yifu,lake,windows,umbrella,flight']=process.argv.slice(2)
const out=(process.env.RESULTS||'../.work/perf')+'/'+tag
const extra=process.env.CONFIG_QUERY||''
assert(!/(target|adaptive|quality|weather|time|seed|pose|measure)=/i.test(extra))
mkdirSync(out,{recursive:true})
const meter=stripTypeScriptTypes(readFileSync(process.env.METER||'src/renderperf/frame-meter.ts','utf8')).replaceAll('export ','')
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--enable-precise-memory-info']})
try{
 const p=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1})
 const errors=[]
 // Off for every formal sample. Trace only a separate diagnostic lap.
 const trace=process.env.TRACE_GC==='1'
 const session=trace?await p.context().newCDPSession(p):null
 const gc=[]
 if(session){
   session.on('Tracing.dataCollected',({value})=>{
     for(const e of value)if(/^(MajorGC|MinorGC|V8.GC_.+|nuist-epoch)$/.test(e.name)&&
        (e.name==='nuist-epoch'||e.dur>=200))gc.push([e.name,e.ts,e.dur,e.pid,e.tid])
   })
   await session.send('Tracing.start',{categories:'-*,v8,disabled-by-default-v8.gc,blink.user_timing,devtools.timeline',transferMode:'ReportEvents'})
 }

 p.on('pageerror',e=>errors.push(String(e)))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
 await p.addInitScript(meter+'\nwindow.Meter=FrameMeter')
 await p.route(/\/src\/main\.ts(?:\?|$)/,async route=>{
   const response=await route.fetch()
   const s=await response.text()
   const needle=/^\s*draw\(f, third, running .*$/m
   assert(needle.test(s))
   const body=s.replace(needle,'\nif(running)window.prepareBench?.(keys);$&\nif(running)window.afterDraw?.(performance.now());else window.interrupt?.("paused");')
      .replace('function frame(now) {','function frame(now) { if(!running)window.interrupt?.("paused");')
   await route.fulfill({response,body})
 })
 const start=performance.now()
 await p.goto('http://localhost:'+port+'/?quality=medium&weather=sun&seed=19&noflash&target='+target+'&adaptive=0&'+extra)
 await p.waitForSelector('#start:enabled',{timeout:120000})
 const readyMs=performance.now()-start
 await p.click('#start');await p.waitForSelector('main',{state:'hidden'})
 const device=await p.evaluate(()=>{
   const g=renderer.getContext(),ex=g.getExtension('WEBGL_debug_renderer_info')
   return {gpu:ex&&g.getParameter(ex.UNMASKED_RENDERER_WEBGL),size:[g.drawingBufferWidth,g.drawingBufferHeight],dpr:devicePixelRatio,
    downloads:performance.getEntriesByType('resource').reduce((n,v)=>n+v.encodedBodySize,0),clockOrigin:performance.timeOrigin}
 })
 const metadata={tag,target,port,extra,readyMs,chrome:browser.version(),...device}
 console.log(metadata)
 const epoch=session?await p.evaluate(()=>performance.mark('nuist-epoch').startTime):0
 for(let round=1;round<=Number(count);round++)for(const name of cases.split(',')){
  const path=out+'/'+name+'-'+round+'.json'
  if(existsSync(path)){
    const prior=JSON.parse(readFileSync(path))
    assert(prior.target===target&&prior.port===port&&(prior.extra||'')===extra&&!prior.errors.length&&prior.report.frames===prior.report.intervals)
    continue
  }
  const report=await p.evaluate(async name=>{
    const f=flight,w=walker,i=renderer.info,gl=renderer.getContext()
    if(w.active)w.fly()
    f.reset()
    const companion=name==='route10',walk=companion||name==='route17',jump=name==='umbrella'
    climate.hour=jump||companion?21:name==='windows'?18.5:13
    climate.weather=jump?'storm':companion?'rain':'sun'
    if(walk&&!w.start(companion?'second':'first'))throw Error(name)
    if(jump&&!w.spawn(-424.7,146.9,-1.199))throw Error('spawn')
    if((jump||companion)&&!w.umbrella)w.toggleUmbrella()
    await new Promise(r=>setTimeout(r,400))
    if(document.body.classList.contains('follow')!==walk){
      for(const type of ['keydown','keyup'])document.dispatchEvent(new KeyboardEvent(type,{code:'KeyC'}))
    }
    if(w.student.ready)await w.student.ready
    const startHeap=performance.memory.usedJSHeapSize
    const meter=new Meter(),sizes=[gl.drawingBufferWidth,gl.drawingBufferHeight],sums={calls:0,triangles:0,passes:0,mirrorCalls:0}
    let frames=0,first,at,last,begin,travel=0,jumps=0,air=0,keys,progress=0
    let nextJump=1,interruption
    const old=renderer.render,auto=i.autoReset
    i.autoReset=false
    let passes=0,mirrorCalls=0
    renderer.render=function(s,c,...args){
      const n=i.render.calls
      const ans=old.call(this,s,c,...args)
      passes++
      if(c!==camera)mirrorCalls+=i.render.calls-n
      return ans
    }
    const stop=reason=>{meter.invalidate();interruption=String(reason?.type||reason)}
    const events=[[document,'visibilitychange'],[window,'resize'],[window,'blur'],[document.querySelector('#quality'),'change'],[document.querySelector('#target'),'change'],[document.querySelector('#adaptive'),'change']].filter(x=>x[0])
    for(const [node,k] of events)node.addEventListener(k,stop)
    window.interrupt=stop
    const clean=()=>{
      delete window.interrupt;delete window.prepareBench;delete window.afterDraw
      for(const [node,k] of events)node.removeEventListener(k,stop)
      if(keys)for(const key of ['ShiftLeft','KeyW','KeyS','Space'])keys.delete(key)
      i.autoReset=auto;renderer.render=old
    }
    const result=await new Promise((resolve,reject)=>{
      const timeout=setTimeout(()=>reject(Error('no complete main-frame sample '+interruption)),52000)
      window.prepareBench=held=>{
        keys=held
        i.reset();passes=mirrorCalls=0
        const t=first===undefined?0:Math.max(0,(performance.now()-first-10000)/1000)
        progress=Math.min(1,t/30)
        const u=progress,turn=Math.sin(6.283185*u)
        if(jump){
          held.add('ShiftLeft');held.delete('KeyW');held.delete('KeyS')
          if(t<30)held.add(t%10<5?'KeyW':'KeyS')
          if(t>=nextJump){w.requestJump?.();nextJump+=3;jumps++}
          if(w.grounded===false)air++
          f.yaw=-1.199;f.pitch=-.095+.05*turn
        }else if(!walk){
          let pose
          if(name==='yifu')pose=[-424.7+69*u,1.76,146.9-26.9*u,-1.199+.24*turn,-.0733]
          if(name==='lake')pose=[-539.8-40*u,15-9*u,299+6*turn,1.64-.6*turn,-.48]
          if(name==='windows')pose=[-668-26*u,3.9,456.4-18*u,.53+.34*turn,.09]
          if(name==='flight')pose=[-799+1530*u,84+12*turn,173-319*u,-1.34+.43*turn,-.59]
          f.p.fromArray(pose);f.yaw=pose[3];f.pitch=pose[4]
        }
      }
      window.afterDraw=now=>{
        first??=now
        if(document.hidden||gl.drawingBufferWidth!==sizes[0]||gl.drawingBufferHeight!==sizes[1])stop('hidden or resized')
        if(interruption){clearTimeout(timeout);reject(Error(interruption));return}
        const report=meter.tick(now)
        if(now-first<10000)return
        if(!begin){begin=f.p.toArray();last=f.p.clone();at=now;return}
        travel+=f.p.distanceTo(last);last.copy(f.p)
        frames++;sums.calls+=i.render.calls;sums.triangles+=i.render.triangles;sums.passes+=passes;sums.mirrorCalls+=mirrorCalls
        if(report){
          clearTimeout(timeout)
          for(const k in sums)sums[k]/=frames
          resolve({...report,...sums,frames,begin,end:f.p.toArray(),at,travel,jumps,air,umbrella:w.umbrella,third:document.body.classList.contains('follow'),
            weather:climate.weather,hour:climate.hour,...i.memory,startHeap,heap:performance.memory.usedJSHeapSize,
            downloads:performance.getEntriesByType('resource').reduce((n,v)=>n+v.encodedBodySize,0),target:document.querySelector('#target')?.value})
        }
      }
    }).finally(clean)
    return result
  },name)
  writeFileSync(path,JSON.stringify({...metadata,name,round,report,errors}))
  const r=report
  console.log(name,round,...[r.averageFPS,r.p95Ms,r.p99Ms,r.over50,r.travel,r.calls,r.mirrorCalls,r.air].map(x=>x.toFixed(2)),r.umbrella,r.third)
  assert.deepEqual(errors,[]);assert.equal(r.intervals,r.frames)
  if(port!=='5173'){assert.equal(r.target,target);if(name==='umbrella')assert(r.air>0&&r.jumps===10&&r.umbrella&&!r.third)}
 }
 if(session){
   const done=new Promise(r=>session.once('Tracing.tracingComplete',r))
   await session.send('Tracing.end');await done
   const anchor=gc.find(([k])=>k==='nuist-epoch')
   assert(anchor)
   const lines=gc.filter(e=>e[3]===anchor[3]&&e[4]===anchor[4]&&e[2]>=1000)
     .map(([name,start,duration])=>({name,at:(start-anchor[1])/1000+epoch,ms:duration/1000}))
   writeFileSync(out+'/gc.json',JSON.stringify(lines))
   console.log('Main thread GC events over 10 ms',lines.filter(e=>e.ms>10).slice(-12))
 }
}finally{await browser.close()}
