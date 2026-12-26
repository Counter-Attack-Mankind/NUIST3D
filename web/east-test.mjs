import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {chromium} from 'playwright-core'
const views=JSON.parse(readFileSync(new URL('./src/east.json',import.meta.url),'utf8'))
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
  const p=await browser.newPage()
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
  await p.goto('http://localhost:5173/?east=met')
  await p.waitForSelector('#start:enabled',{timeout:60000})
  assert.equal(await p.textContent('#title'),views[0].name)
  await p.click('#start')
  await p.waitForSelector('main',{state:'hidden'})
  async function check(v){
    await p.waitForFunction(name=>document.querySelector('#mode').textContent.includes(name),v.name,{timeout:5000})
    const [pos,blocked]=await p.evaluate(()=>[[...flight.p.toArray(),flight.yaw,flight.pitch],flight.world.blocked(flight.p)])
    assert.equal(blocked,false,v.id)
    assert(pos.every((a,i)=>Math.abs(v.pose[i]-a)<.001),v.id+' '+pos)
  }
  for(const v of views){
    await check(v)
    await p.keyboard.press('BracketRight')
  }
  await check(views[0])
  await p.keyboard.press('BracketLeft')
  await check(views.at(-1))
  await p.evaluate(()=>{flight.p.y+=3})
  await p.keyboard.press('r')
  await check(views.at(-1))
  assert.deepEqual(errors,[])
  console.log('East views verified',views.length)
}finally{await browser.close()}
