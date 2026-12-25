import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync} from 'node:fs'
const dir='../.work/stage4/'+(process.argv[2]||'after')
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const p=await browser.newPage({viewport:{width:1920,height:1080}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text());if(m.text().startsWith('Campus'))console.log(m.text())})
 await p.goto('http://localhost:5173/')
 await p.waitForSelector('#start:enabled',{timeout:60000})
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 for(const [name,...pose] of [['high',-247,90,110,0,-.65],['low',-246,5,59,.08,-.1],['ding',-246.4,1.65,49.2,.14,-.04],['auto',-425,2,6,1.724,0]]){
  await p.evaluate(([x,y,z,yaw,pitch])=>{flight.reset();flight.p.set(x,y,z);Object.assign(flight,{yaw,pitch})},pose)
  await p.waitForTimeout(950)
  console.log(name,await p.evaluate(async()=>{
   const frame=()=>new Promise(requestAnimationFrame)
   let start=await frame(),now=start
   for(let i=0;i<90;i++)now=await frame()
   const {calls,triangles}=renderer.info.render
   return {ms:(now-start)/90,calls,triangles,heap:performance.memory?.usedJSHeapSize,blocked:flight.world.blocked(flight.p)}
  }))
  await p.screenshot({path:dir+'/'+name+'.jpg',quality:94})
 }
 assert.deepEqual(errors,[])
}finally{await browser.close()}
