import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync,readFileSync} from 'node:fs'
const ground=process.argv.includes('--ground')
const water=process.argv.includes('--water')
const flora=process.argv.includes('--flora')
const east=process.argv.includes('--east')
const dir=(east?'../.work/e5/':flora?'../.work/flora/':water?'../.work/river/':ground?'../.work/env1/':'../.work/stage4/')+(process.argv[2]||'after')
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const p=await browser.newPage({viewport:{width:1920,height:1080}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text());if(m.text().startsWith('Campus'))console.log(m.text())})
 const season=process.argv.find(arg=>/^--(spring|autumn)$/.test(arg))?.slice(2)
 await p.goto('http://localhost:5173/'+(season?'?season='+season:''))
 await p.waitForSelector('#start:enabled',{timeout:60000})
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 const groundViews=process.argv.includes('--pan')?[['pan',333,1.78,-189,-.405,-.29]]:[
  ['met',599.196,-8.227,-145.949,.14544,.16],
  ['low',600.79,-5.927,-135.065,.14544,-.16],
  ['entry',603.109,5,-119.234,.14544,-.18],
  ['high',597,60,-90,.14544,-.82],
  ['west',-814,1.724,-112,0,-.35],
  ['central',244.73,1.73,2,.0764,-.1],
  ['wen',514,-8.283,-96,1.72,.04]
 ]
 const riverViews=[
  ['summit',623.41,-5.628,-407.45,-2.88,-.15],
  ['bridge',628,-6,-390,.27,-.12],
  ['trail',644,-8.27,-390,-2.87,-.16],
  ['westTrail',621.88,-8.27,-351,.265,-.14],
  ['bank',630,-8.32,-382,-2.87,-.19],
  ['deck',646,5,-348,-2.87,-.68],
  ['canal',603,60,-456,-2.87,-.82],
  ['pond',-285,5,-136,0,-.32],
  ['pool',130,5,-242,0,-.33],
  ['lake',-600,30,380,0,-.63],
  ['lakeClose',-549.9,9,349,0,-.58],
  ['stream',-521,25,0,0,-.6]
 ]
 const floraViews=[groundViews[0],groundViews[2],groundViews[3],groundViews[6],
  ['stairs',608.7,-6,-161.7,.32,.04],
  ['row',401,-8.35,-77,.1,.18],
  ['crown',400,-4,-77,-.04,.2],
  ['grove',396,5,-47,.04,-.35],
  ['eastBank',648,-6,-367,-.72,-.25]]
 const eastViews=JSON.parse(readFileSync(new URL('./src/east.json',import.meta.url),'utf8')).map(v=>[v.id,...v.pose])
 for(const [name,...pose] of east?eastViews:flora?(season?floraViews.slice(5,7):floraViews):water?riverViews:ground?groundViews:[['high',-247,90,110,0,-.65],['low',-246,5,59,.08,-.1],['ding',-246.4,1.65,49.2,.14,-.04],['auto',-425,2,6,1.724,0]]){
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
