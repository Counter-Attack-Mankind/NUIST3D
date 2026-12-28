// Deterministic simulation independent of GPU frame rate.
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {staged} from './staged.mjs'
const candidate=process.argv[2]||'main',folder='../.work/evening/'
mkdirSync(folder,{recursive:true})
const {server,base}=await staged(candidate==='main'?null:candidate,'evening')
const browser=await chromium.launch({channel:'chrome'})
try{
 const p=await browser.newPage()
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='log')console.log(m.text().slice(0,344))})
 await p.route('**/walk.html*',r=>r.fulfill({contentType:'text/html',body:'<body></body>'}))
 await p.goto(base+'/walk.html'+(candidate==='lite'?'?lite':''))
 const results=await p.evaluate(async()=>{
   const [{campus},{Flight},{Explorer},{Ambience},T]=await Promise.all([import('/src/campus.ts'),import('/src/flight.ts'),import('/src/explore/walk.ts'),import('/src/explore/audio.ts'),import('/node_modules/.vite/deps/three.js')])
   const {world,fleet,source}=await campus(()=>{})
   const f=new Flight(world)
   const person=new Explorer(f,new T.Scene(),fleet,new Ambience(),s=>console.log(s))
   const notes=[]
   const keys=new Set(['ShiftLeft'])
   const fmt=v=>v.toArray().map(t=>+t.toFixed(3))
   for(const place of ['start','meet','lake','north','library']){
     const ok=person.visit(place)
     notes.push({place,ok,p:fmt(person.p)})
   }
   for(const section of ['first','second']){
     if(section==='first')person.start(section)
     else{
       const pos=person.p.clone(),friend=person.other.p.clone()
       person.guide()
       if(!person.guiding||!person.together||!person.p.equals(pos)||!person.other.p.equals(friend))throw Error('discontinuous journey')
     }
     let count=0,dist=0,maxGap=0,regroups=0,close=0
     while(person.guiding&&count<11000){
       const prev=person.p.clone(),last=person.other.p.clone()
       const dt=[.1,.06,.016,.032,.05][count%5]
       person.update(dt,keys)
       dist+=prev.distanceTo(person.p)
       if(person.together&&section==='second'){
         const gap=person.other.p.distanceTo(person.p)
         maxGap=Math.max(maxGap,gap)
         if(last.distanceTo(person.other.p)>.66)regroups++
         if(gap<.38)close++
       }
       count++
     }
     const ok=(section==='first'?person.nearMeet:person.nearLake)&&person.together&&!person.journey&&regroups===0&&maxGap<3
     notes.push({section,ok,count,dist,maxGap,close,regroups,p:fmt(person.p)})
     console.log(JSON.stringify(notes.at(-1)))
   }
   for(const place of ['start','meet','lake','north','library']){
     for(const kind of ['bike','scooter']){
       person.visit(place)
       const mounted=person.mount(kind,true),item=fleet.active
       const s=person.p.clone()
       for(let i=0;i<40;i++)person.update(.03,new Set(['KeyW']))
       const length=person.p.distanceTo(s)
       const phase=fleet.phase
       const exit=person.dismount()
       let parked=false
       if(mounted){
         const check=person.p.clone()
         for(let y=.28;y<1.048;y+=.073){
           const contact=world.contact(check.copy(item.p).add(new T.Vector3(0,y,0)),.26)
           if(contact?.name.startsWith(item.label)){parked=true;break}
         }
       }
       const ok=mounted&&length>1.85&&exit&&parked&&phase>2
       notes.push({place,kind,ok,model:item?.model,exit,length,parked,phase,start:fmt(s),p:fmt(person.p)})
       if(!ok)console.log(JSON.stringify(notes.at(-1)))
     }
   }
   return {notes,source}
 })
 writeFileSync(folder+'stroll-'+candidate+'.json',JSON.stringify(results,null,2))
 assert.deepEqual(errors,[])
 assert(results.notes.every(n=>n.ok))
}finally{await browser.close();server?.close()}
