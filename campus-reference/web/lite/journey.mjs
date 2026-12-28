// End-to-end release check. The whole walk runs on the normal game clock,
// with touch controls and the public HUD only. No imports from the game.
import {chromium} from 'playwright-core'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
import assert from 'node:assert/strict'
import {work,sha} from './prepare.mjs'
const tag=process.argv[2]||'journey'
assert(/^journey[\w-]*$/.test(tag))
const out=join(work,'..',tag)
mkdirSync(out,{recursive:true})
const url='http://127.0.0.1:5186/NUIST3D/'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const p=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2})
const errors=[],samples=[]
const stamp=()=>Date.now()
const result={url,start:stamp(),entry:sha(readFileSync(join(work,'site/index.html'))),samples,errors,ok:false}
p.on('pageerror',e=>errors.push(e.message))
p.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
p.on('request',r=>{if(r.method()!=='GET'||(/^https?:/.test(r.url())&&!r.url().startsWith(url)))errors.push('unexpected '+r.method()+' request')})
const status=()=>p.evaluate(()=>{
  const text=id=>document.getElementById(id).textContent
  return {mode:text('mode'),guide:text('guideBtn'),focus:text('focus'),speed:+text('speed'),weather:text('skyLabel'),fps:text('fps')}
})
const save=()=>writeFileSync(join(out,'progress.json'),JSON.stringify(result,null,2))
const shot=async name=>p.screenshot({path:join(out,name+'.jpg'),quality:88})
const delay=n=>p.waitForTimeout(n)
const tap=id=>p.tap('#'+id)
const expectGuide=async label=>p.waitForFunction(s=>document.getElementById('guideBtn').textContent===s,label,{timeout:5000})
const fast=async leg=>{
  await expectGuide('停下')
  const rect=await p.locator('#actionBtn').boundingBox()
  const cd=await p.context().newCDPSession(p)
  await cd.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:rect.x+rect.width/2,y:rect.y+rect.height/2,id:1}]})
  const begin=stamp()
  let prior=Infinity,lastFrame=0,fastFrames=0
  try{
    for(;;){
      await delay(1800)
      const row=await status()
      const seconds=(stamp()-begin)/1000
      const remaining=Number(row.focus.match(/(\d+) m/)?.[1]??0)
      samples.push({leg,seconds,remaining,...row})
      save()
      assert.match(row.weather,/21:00/)
      assert.equal(row.mode.includes('同行'),leg===2||row.guide==='去湖边')
      assert(remaining<=prior+1,'incorrect destination')
      if(row.speed>10)fastFrames++
      if(row.guide!=='停下'){
        assert.equal(row.guide,leg===1?'去湖边':'弹吉他')
        assert.equal(remaining,0)
        assert(fastFrames>30)
        console.log('reached',leg,seconds,row.guide)
        break
      }
      if(lastFrame===0||seconds-lastFrame>=35||remaining<=10&&prior>10){
        console.log(leg,seconds,row.focus,row.fps)
        await shot('leg'+leg+'-'+Math.round(seconds))
        lastFrame=seconds
      }
      prior=remaining
      assert(seconds<(leg===1?185:346),'walk timeout')
      assert.deepEqual(errors,[])
    }
  }finally{
    await cd.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
    await cd.detach()
  }
}
try{
 const response=await p.goto(url+'?stroll=first&time=night')
 assert.equal(sha(await response.body()),result.entry)
 await p.waitForSelector('#start:enabled',{timeout:90000})
 const letter='今晚的湖边很美。'
 await p.fill('#letter',letter)
 await p.setInputFiles('#song','public/dusk.mp3')
 await tap('start')
 await fast(1)
 await delay(1500);await shot('meet')
 await tap('guideBtn')
 await fast(2)
 await delay(1400);await shot('lake')
 await tap('guideBtn')
 await expectGuide('留言')
 await delay(1300)
 assert(await p.evaluate(()=>document.body.classList.contains('playing')))
 assert(!await p.isVisible('#stick'))
 assert(!await p.isVisible('#radar'))
 await tap('guideBtn')
 await p.waitForSelector('#words:visible')
 assert.equal(await p.innerText('#words'),letter)
 assert(!await p.locator('#notice').isVisible())
 await shot('letter')
 await tap('actionBtn')
 await p.waitForSelector('#words',{state:'hidden'})
 await expectGuide('弹吉他')
 assert(await p.isVisible('#stick'))
 await tap('pause')
 await p.waitForSelector('main:visible')
 assert.deepEqual(errors,[])
 result.ok=true
 console.log('Release journey passed',samples.length,'samples')
}finally{
 result.end=stamp()
 save()
 await browser.close()
}
