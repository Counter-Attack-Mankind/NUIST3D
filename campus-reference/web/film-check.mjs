// Validate the five camera samples per second, the connecting chords and the actual replay controls.
import {chromium} from 'playwright-core'
import {staged} from './staged.mjs'
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
const validate=process.argv[2]==='check',tag=process.argv[3]
const {server,base}=await staged(tag)
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const dir='../.work/dual/'
const clips=['a','w'].map(k=>JSON.parse(readFileSync('../data/reconstruction/dual/'+k+'.json')))
const errors=[]
try{
 const page=await browser.newPage({viewport:{width:1280,height:720}})
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error'||/GL_INVALID|WebGL: INVALID/.test(m.text())){console.error(m.text().slice(0,500));errors.push(m.text().slice(0,200))}})
 await page.goto(base+'/?film=w69')
 await page.waitForSelector('#start:enabled',{timeout:55000})
 const result=await page.evaluate(clips=>{
   const rows=[],hits={},f=flight,p=f.p.clone(),q=f.p.clone(),w=f.world
   let sampled=0,chords=0
   for(const group of clips)for(let k=0;k<group.length;k++){
     const v=group[k]
     const samples=[v.pose,...v.between]
     const contacts=[]
     for(let i=0;i<5;i++){
       const cut=v.cut&&i+1===(v.cutAt??5)
       const a=samples[i],b=cut?a:(samples[i+1]??group[k+1]?.pose??a)
       const len=p.fromArray(a).distanceTo(q.fromArray(b))
       if(!Number.isFinite(len))throw Error('nonfinite '+v.id)
       if(len*5>(v.id.startsWith('a')?33:8))throw Error('unmarked cut '+v.id+' '+len*5+' m/s')
       const N=Math.max(1,Math.ceil(len/.215))
       for(let j=0;j<N;j++){
         p.fromArray(a).lerp(q,j/N)
         const h=w.contact(p,.48)
         if(!j)sampled++
         else chords++
         if(h){
           hits[h.name]=(hits[h.name]||0)+1
           contacts.push([i/5+j/N/5,h.name,p.toArray(),h.depth,h.normal.toArray()])
         }
       }
     }
     if(contacts.length)rows.push([v.id,contacts])
   }
   return {sampled,chords,hits,rows}
 },clips)
 writeFileSync(dir+'contact-'+(tag||'main')+'.json',JSON.stringify(result))
 console.log('samples',result.sampled,result.chords,'seconds with contact',result.rows.length,result.rows.map(r=>r[0]).join(' '))
 console.log(result.hits)
 if(validate){
   assert.equal(result.rows.length,0)
   for(const k of ['w69','a167','a72','w958','w89']){
     if(k!=='w69'){
       await page.goto(base+'/?film='+k)
       await page.waitForSelector('#start:enabled',{timeout:55000})
     }
     const segment=clips.flat().find(e=>e.id===k)
     const xyz=await page.evaluate(()=>flight.p.toArray())
     assert.deepEqual(xyz,segment.pose.slice(0,3))
     await page.click('#start')
     await page.waitForSelector('main',{state:'hidden'})
     await page.keyboard.press('BracketRight')
     const next=await page.evaluate(()=>flight.p.toArray())
     assert.notDeepEqual(xyz,next)
     await page.keyboard.press('BracketLeft')
     await page.keyboard.press('v')
     await page.waitForFunction(()=>document.querySelector('#mode').textContent.includes('路线播放'))
     await page.waitForFunction(name=>document.querySelector('#mode').textContent.includes(name),
       clips.flat()[clips.flat().indexOf(segment)+1].name,{timeout:7500})
     await page.keyboard.press('v')
     await page.waitForFunction(()=>!document.querySelector('#mode').textContent.includes('路线播放'))
     const live=await page.evaluate(()=>flight.p.toArray())
     if(k==='a72')assert(live[1]>65)
     if(k==='w89')assert(live[0]>0)
     assert.notDeepEqual(live,xyz)
     await page.keyboard.press('r')
     assert(await page.evaluate(()=>!flight.free&&!flight.world.blocked(flight.p)))
   }
 }
 assert.deepEqual(errors,[])
}finally{server?.close();await browser.close()}

