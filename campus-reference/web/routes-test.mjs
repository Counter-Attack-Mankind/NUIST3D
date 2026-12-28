// Check the local R11 bookmarks in the live game, independent of render-only captures.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {chromium} from 'playwright-core'
const stops=JSON.parse(readFileSync('../data/reconstruction/routes/views.json'))
assert.equal(new Set(stops.map(r=>r.id)).size,stops.length)
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
  const p=await browser.newPage({viewport:{width:1280,height:720}})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,250))})
  await p.goto('http://localhost:5173/?route=binjiang')
  await p.waitForSelector('#start:enabled',{timeout:90000})
  assert.equal(await p.innerText('#title'),stops[0].name)
  const contacts=[]
  const check=async i=>{
    const stop=stops[i]
    const state=await p.evaluate(()=>{
      const f=flight
      return {pose:[...f.p.toArray(),f.yaw,f.pitch],hit:f.world.contact(f.p,.48)?.name,altitude:f.altitude}
    })
    if(state.hit||!(state.altitude>=.48))contacts.push([stop.id,state])
    assert.deepEqual(state.pose,stop.pose.slice(0,5),stop.id)
  }
  await check(0)
  await p.click('#start')
  await p.waitForFunction(()=>document.pointerLockElement)
  for(let i=1;i<stops.length;i++){
    await p.keyboard.press('BracketRight')
    await p.waitForFunction(name=>document.getElementById('mode').textContent.includes(name),stops[i].name)
    await check(i)
  }
  await p.keyboard.press('BracketRight')
  await check(0)
  await p.keyboard.press('Shift+BracketRight')
  await check(10)
  await p.keyboard.press('Shift+BracketLeft')
  await check(0)
  await p.keyboard.press('r')
  await check(0)
  console.log('Stops',stops.length,'contacts',JSON.stringify(contacts),'errors',errors)
  assert.deepEqual(contacts,[])
  assert.deepEqual(errors,[])
}finally{await browser.close()}
