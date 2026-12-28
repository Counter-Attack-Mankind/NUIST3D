import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {mkdirSync,readFileSync} from 'node:fs'
const dest='../.work/nav/'
mkdirSync(dest,{recursive:true})
const b=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const p=await b.newPage({viewport:{width:1440,height:900}})
 p.setDefaultTimeout(8000)
 const errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)})
 p.on('console',e=>{if(e.type()==='error'){errors.push(e.text());console.log(e.text().slice(0,400))}})
 await p.goto('http://localhost:5173/')
 await p.waitForSelector('#start:enabled',{timeout:60000})
 await p.click('#start')
 const live=()=>p.waitForFunction(()=>document.pointerLockElement!==null&&document.querySelector('main').hidden)
 await live()
 const shot=async n=>{await p.waitForTimeout(640);await p.screenshot({path:dest+n+'.jpg',quality:94})}
 await shot('home')
 await p.keyboard.press('m')
 await p.waitForSelector('#atlas')
 await shot('atlas')
 for(const id of ['mini','atlas']){
   assert(await p.evaluate(id=>{
     const c=document.getElementById(id),ctx=c.getContext('2d')
     const pixels=ctx.getImageData(0,0,c.width,c.height).data
     return pixels.some((v,i)=>i%4===0&&v===227&&pixels[i+1]===32&&pixels[i+2]===50)
   },id))
 }
 const rect=await p.locator('#atlas').boundingBox()
 const s=Math.min(rect.width/2400,rect.height/1400)
 await p.mouse.click(rect.x+rect.width/2-903*s,rect.y+rect.height/2-390*s)
 await live()
 const pos=()=>p.evaluate(()=>flight.p.toArray())
 const [x,y,z]=await pos()
 console.log('West',x,y,z)
 assert(Math.abs(x+903)<3&&Math.abs(z+310)<3)
 await shot('west')
 await p.keyboard.down('Space')
 await p.waitForFunction(h=>flight.p.y>h+.5,y)
 await p.keyboard.up('Space')
 await p.keyboard.down('Shift')
 await p.waitForFunction(h=>flight.p.y<h,y)
 await p.keyboard.up('Shift')
 await p.keyboard.press('m')
 await p.waitForSelector('#atlas')
 await p.keyboard.press('m')
 await live()
 await p.keyboard.press('m')
 await p.getByRole('button',{name:'群英河'}).click()
 await live()
 assert.equal((await pos())[0],628)
 const measurements=await p.evaluate(()=>{
   const f=flight
   f.p.set(628,-9.6,-390);f.yaw=3.42;f.pitch=-.22
   const h=f.world.water(628,-390)
   return [h,f.world.ground(628,-390,h-.05),f.world.ground(618,-390,h-.05)]
 })
 console.log('Water and bed',measurements)
 assert(measurements[0]-measurements[1]>1)
 await shot('water')
 await p.keyboard.press('l')
 await p.waitForFunction(()=>!flight.landing&&Math.abs(flight.altitude-.48)<.01)
 await p.keyboard.down('Shift')
 await p.waitForFunction(()=>flight.depth>1)
 await p.keyboard.up('Shift')
 await shot('dive')
 console.log('Dive',await pos())
 await p.keyboard.down('Space')
 await p.waitForFunction(()=>flight.p.y> -10)
 await p.keyboard.up('Space')
 const checks=await p.evaluate(()=>{
   const f=flight
   function step(keys,n){for(let i=0;i<n;i++)f.update(1/60,new Set(keys))}
   f.stop();f.p.set(628,-10,-390);step(['ShiftLeft'],180)
   const bottom=[f.depth,f.altitude,f.world.blocked(f.p)]
   f.reset();f.p.y=90;step(['KeyW','KeyD','Space'],100)
   const max=f.velocity.length()*3.6
   f.reset();f.p.set(514,-8.25,-127);f.yaw=-2.97;f.pitch=-.35
   return {bottom,max}
 })
 console.log(checks)
 assert(checks.bottom[0]>1&&checks.bottom[1]>=.47&&!checks.bottom[2])
 assert(Math.abs(checks.max-48)<.01)
 await shot('grass')
 await p.evaluate(()=>{flight.p.set(511,-9.28,-115);flight.pitch=-.4})
 await shot('blades')
 await p.goto('http://localhost:5173/?west=north')
 await p.waitForSelector('#start:enabled',{timeout:60000})
 await p.click('#start')
 await live()
 const west=JSON.parse(readFileSync(new URL('./src/west.json',import.meta.url)))
 assert.deepEqual(west.slice(0,7).map(v=>v.id),['north','junction','street','shops','west','road','overview'])
 for(const {id,name} of west){
   await p.waitForFunction(text=>document.querySelector('#mode').textContent.includes(text),name).catch(async e=>{console.log('Seeking',name,'got',await p.innerText('#mode'));throw e})
   const state=await p.evaluate(()=>[flight.world.blocked(flight.p),flight.altitude])
   assert(!state[0]&&Number.isFinite(state[1]),id)
   await p.keyboard.press('BracketRight')
 }
 await p.waitForFunction(()=>document.querySelector('#mode').textContent.includes('西苑北门内侧'))
 assert.deepEqual(errors,[])
}finally{await b.close()}
