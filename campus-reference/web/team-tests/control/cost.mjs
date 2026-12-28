// Diagnostics only. GL instrumentation and screenshots must stay out of the timed loop.
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [tag='cost',opts='target=60']=process.argv.slice(2)
const dir=(process.env.RESULTS||'../.work/realism')+'/'+tag
mkdirSync(dir,{recursive:true})
const b=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const p=await b.newPage({viewport:{width:1440,height:900}})
const errors=[],out=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,240))})
try{
 await p.goto('http://localhost:5193/?quality=medium&time=13&weather=sun&noflash&seed=19&'+opts)
 await p.waitForSelector('#start:enabled',{timeout:120000})
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 for(const [name,x,y,z,yaw,pitch] of [
   ['yifu',-403.3,1.76,138.56,-1.0,-.0733],['route17',-840,1.71,-287,-1.645,-.08],
   ['rain',-424.7,1.72,146.9,-1.199,-.08],['high',-372,92,84,-.98,-.59]]){
   await p.evaluate(([name,x,y,z,yaw,pitch])=>{
     flight.reset();flight.p.set(x,y,z);flight.yaw=yaw;flight.pitch=pitch
     climate.weather=name==='rain'?'storm':'sun';climate.hour=name==='rain'?21:13
     climate.wetness=climate.puddleDepth=name==='rain'?1:0
   },[name,x,y,z,yaw,pitch])
   await p.waitForTimeout(1200)
   const r=await p.evaluate(async()=>{
     const data=new Map(),f=flight,g=renderer.getContext()
     const fn=renderer.renderBufferDirect,draw=renderer.render
     let index=0
     const last=[]
     const d=renderer.info
     renderer.renderBufferDirect=function(c,s,geo,m,o,...args){
       const cat=(o.name.startsWith('植被')?'tree':o.isInstancedMesh?'inst':'single')
       const k=cat+' '+(m.name||m.type)
       const row=data.get(k)||{key:k,count:0,tris:0}
       const n=d.render.triangles
       fn.call(this,c,s,geo,m,o,...args)
       row.count++;row.tris+=d.render.triangles-n
       data.set(k,row)
     }
     renderer.render=function(s,c){
       draw.call(this,s,c)
       if(c===camera)renderer.renderBufferDirect=fn
     }
     await new Promise(requestAnimationFrame);renderer.render=draw;renderer.renderBufferDirect=fn
     const samples=[]
     renderer.render=function(s,c){
       const t=performance.now()
       draw.call(this,s,c)
       if(c===camera)samples.push(performance.now()-t)
     }
     for(let i=0;i<120;i++)await new Promise(requestAnimationFrame)
     renderer.render=draw
     samples.sort((a,b)=>a-b)
     return {multi:!!g.getExtension('WEBGL_multi_draw'),groups:[...data.values()],median:samples[60],p95:samples[114],...d.memory}
   })
   const top=k=>r.groups.sort((a,b)=>b[k]-a[k]).slice(0,6).map(x=>[x.key,x[k]])
   console.log(name,r.multi,r.median,r.p95,JSON.stringify(top('count')),JSON.stringify(top('tris')))
   out.push({name,...r})
   await p.screenshot({path:dir+'/'+name+'.jpg',quality:92})
 }
 writeFileSync(dir+'/cost.json',JSON.stringify({opts,out,errors}))
 assert.deepEqual(errors,[])
}finally{await b.close()}
