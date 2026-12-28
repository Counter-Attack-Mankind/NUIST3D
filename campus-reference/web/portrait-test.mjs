// Mobile framing regression, exercised through the Vite local test hooks.
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const out='../.work/evening/portrait/'
mkdirSync(out,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const p=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2})
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('console',e=>{if(e.type()==='error')errors.push(e.text())})
try{
 await p.goto('http://localhost:5173/?stroll=first&time=night')
 await p.waitForSelector('#start:enabled',{timeout:90000})
 await p.tap('#start')
 await p.waitForFunction(()=>window.walker?.guiding)
 await p.evaluate(()=>{
   const keys=new Set(['ShiftLeft'])
   for(let i=0;i<2000&&walker.guiding;i++)walker.update(.1,keys)
   if(!walker.together||!walker.nearMeet)throw Error('meet')
   window.capturePeople=()=>{
     const list=[walker.student,walker.companion].map(actor=>{
       const v=actor.root.position.clone()
       return [.1,1,1.71].map(h=>v.clone().setY(v.y+h*actor.root.scale.y).project(camera).toArray().map(n=>+n.toFixed(4)))
     })
     return {list,blocked:flight.world.blocked(camera.position,.17)}
   }
 })
 const sample=async name=>{
   await p.waitForTimeout(1100)
   const r=await p.evaluate(()=>capturePeople())
   await p.screenshot({path:out+name+'.jpg',quality:90})
   return {name,...r}
 }
 const results=[await sample('meet')]
 await p.tap('#guideBtn')
 await p.waitForFunction(()=>walker.guiding)
 for(const n of ['turn','steps','paving','road'])results.push(await sample(n))
 await p.tap('#pause')
 await p.tap('[data-sky=rain]')
 await p.tap('#start')
 await p.tap('#umbrellaBtn')
 results.push(await sample('umbrellas'))
 await p.tap('#umbrellaBtn')
 await p.tap('#pause')
 await p.tap('[data-sky=sun]')
 await p.tap('#start')
 await p.evaluate(()=>{
   const keys=new Set(['ShiftLeft'])
   for(let i=0;i<4000&&walker.guiding;i++)walker.update(.1,keys)
   if(!walker.nearLake)throw Error('lake')
 })
 results.push(await sample('lake'))
 await p.tap('#guideBtn')
 await p.waitForFunction(()=>walker.guitar)
 results.push(await sample('music'))
 writeFileSync(out+'frames.json',JSON.stringify({results,errors},null,2))
 for(const {name,list,blocked} of results){
   const max=Math.max(...list.flat().map(([x])=>Math.abs(x)))
   console.log(name,max,blocked)
   assert(!blocked,name+' camera blocked')
   assert(max<.9&&list.flat().every(([x,y,z])=>Math.abs(y)<1&&Math.abs(z)<1),name+' framing')
 }
 assert.deepEqual(errors,[])
}finally{await browser.close()}
