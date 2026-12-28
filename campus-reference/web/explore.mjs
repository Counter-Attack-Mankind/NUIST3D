// Browser smoke and field sheets. Run on Chrome with the existing Vite server.
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {staged} from './staged.mjs'
const [candidate='main',target='desk',album='qa',url]=process.argv.slice(2)
const folder='../.work/evening/'+album+'/'
mkdirSync(folder,{recursive:true})
const {server,base}=url?{base:url}:await staged(candidate==='main'?null:candidate,'evening')
const mobile=target==='mobile'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--autoplay-policy=user-gesture-required']})
const p=await browser.newPage(mobile?{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2}:{viewport:{width:1440,height:900}})
const errors=[],metrics=[]
const origin=new URL(base).origin
p.on('request',r=>{
 if(!['GET','HEAD'].includes(r.method())||(/^https?:/.test(r.url())&&new URL(r.url()).origin!==origin))errors.push(r.method()+' '+r.url())
})
await p.addInitScript(()=>{
  const Audio=window.Audio
  window.Audio=class extends Audio{
    constructor(...args){super(...args);window.currentTrack=this}
  }
})
const log=s=>console.log(s)
p.on('console',m=>{if(/error|warning/.test(m.type()))log(m.text().slice(0,440));if(m.type()==='error')errors.push(m.text().slice(0,230))})
p.on('pageerror',e=>{errors.push(String(e));log(String(e))})
const wait=ms=>p.waitForTimeout(ms)
const click=async selector=>mobile?p.tap(selector):p.click(selector)
const press=key=>p.keyboard.press(key)
const shot=async(name,delay=480)=>{
 await wait(delay)
 const m=await p.evaluate(()=>[document.querySelector('#mode').textContent,document.querySelector('#fps').textContent,performance.memory?.usedJSHeapSize,window.renderer?.info.render.calls,window.renderer?.info.render.triangles,window.flight?.p.toArray(),window.audio?.ctx?.state,window.walker?.mode])
 metrics.push([name,...m]);log(name+' '+JSON.stringify(m))
 await p.screenshot({path:folder+name+'.jpg',quality:91})
}
const resume=async()=>{
 await click('#start')
 await p.waitForSelector('main',{state:'hidden',timeout:4500})
}
const pause=async()=>{
 if(mobile)await click('#pause')
 else await press('Escape')
 await p.waitForSelector('main',{timeout:4500})
}
const drag=async(x,y,dx,dy,ms=620)=>{
 const c=await p.context().newCDPSession(p)
 const run=(type,f)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:x+dx*f,y:y+dy*f,id:1}]})
 await run('touchStart',0)
 for(let i=1;i<=8;i++)await run('touchMove',i/8)
 await wait(ms);await run('touchEnd',0)
 await c.detach()
}
const joy=async()=>{
 const r=await p.locator('#stick').boundingBox()
 await drag(r.x+r.width*.5,r.y+r.height*.5,0,-r.height*.47,1060)
}
try{
 const start=performance.now()
 await p.goto(base+'/?'+(mobile?'':'quality=medium'))
 await p.waitForSelector('#start:enabled',{timeout:135000})
 log('Loaded '+(performance.now()-start))
 await shot('home')
 if(mobile){
   await resume()
   await joy()
   await drag(244,352,72,-61)
   await shot('drone')
   await click('#upBtn');await click('#viewBtn')
   await click('#openHudMap');await shot('map')
   await click('#zoomIn')
   const rect=await p.locator('#atlas').boundingBox()
   await drag(rect.x+rect.width*.4,rect.y+rect.height*.6,57,-35,52)
   assert(await p.locator('#atlas').isVisible())
   await click('#scope')
   await click('#closeMap')
   await pause()
 }
 await click('[data-mode=foot]')
 await click('#mapOpen')
 await click('#closeMap')
 assert(await p.locator('main').isVisible())
 assert.equal(await p.locator('[data-mode=foot]').getAttribute('aria-pressed'),'true')
 await click('#mapOpen')
 await click('#sites button:text-is("滨江楼北")')
 await shot('north',900)
 assert.match(await p.locator('#mode').innerText(),/步行/)
 await pause()
 await p.selectOption('#spot','start')
 await click('[data-sky=rain]')
 await click('[data-hour="18.5"]')
 await resume()
 await shot('start',1100)
 if(mobile){
   await click('#umbrellaBtn')
   await joy();await drag(201,325,93,24)
 }else{
   await press('u')
   await p.keyboard.down('w')
   await wait(1083)
   await p.keyboard.up('w')
 }
 await shot('umbrella')
 if(mobile)await click('#viewBtn')
 else await press('c')
 await shot('under')
 await pause()
 await click('[data-sky=sun]')
 await click('[data-hour="13"]')
 await p.selectOption('#spot','meet')
 await resume()
 await shot('meet')
 await pause()
 await click('[data-mode=bike]')
 await resume()
 await shot('bike')
 if(mobile)await joy()
 else{
   await p.keyboard.down('w');await wait(1100);await p.keyboard.up('w')
 }
 await shot('pedal')
 if(mobile)await click('#rideBtn')
 else await press('e')
 await shot('park')
 await pause()
 await click('[data-mode=scooter]')
 await click('[data-hour="6"]')
 await click('[data-sky=storm]')
 await resume()
 await shot('scooter')
 await pause()
 await click('[data-sky=sun]')
 await p.selectOption('#spot','lake')
 await click('[data-mode=foot]')
 await click('[data-hour="21"]')
 await click('#journey summary')
 await p.check('#friend')
 await p.setInputFiles('#song','../../campus-lite/dusk.mp3')
 await p.fill('#letter','晚风刚好，我有话想对你说。')
 await resume()
 await shot('lake',1200)
 if(mobile)await click('#guideBtn')
 else await press('j')
 await shot('guitar',1000)
 assert(await p.evaluate(()=>currentTrack.src.startsWith('blob:')&&!currentTrack.paused&&currentTrack.currentTime>0))
 if(mobile)await click('#guideBtn')
 else await press('h')
 await shot('words')
 assert.equal(await p.locator('#words').isVisible(),true)
 if(mobile){
   await p.setViewportSize({width:844,height:390});await shot('landscape')
 }
 if(mobile)await click('#actionBtn')
 else await press('j')
 await p.waitForSelector('#words',{state:'hidden',timeout:2500})
 assert(await p.evaluate(()=>!currentTrack.src.startsWith('blob:')&&!currentTrack.paused))
 await pause()
 await click('#clearSong')
 await p.selectOption('#leg','first')
 await resume()
 await shot('route',1480)
 assert.match(await p.locator('#focus').innerText(),/文园 10/)
 if(mobile)await click('#guideBtn')
 else await press('g')
 await pause()
 assert.deepEqual(errors,[])
}finally{
 writeFileSync(folder+'status.json',JSON.stringify({errors,metrics},null,2))
 await browser.close();server?.close()
}
