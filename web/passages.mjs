import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const p=await browser.newPage()
 p.on('pageerror',console.error)
 p.on('console',m=>{if(m.type()==='error')console.error(m.text())})
 await p.goto('http://localhost:5173/')
 await p.waitForSelector('#start:enabled',{timeout:30000})
 const rows=await p.evaluate(()=>{
   const f=flight
   // Blender local right/forward axes to Web X/Z.
   function local(cx,cz,a,u,v){
     return [cx+u*Math.cos(a)-v*Math.sin(a),cz-u*Math.sin(a)-v*Math.cos(a)]
   }
   const auto=u=>local(-464.962,12.558,.1533,u,0)
   const east=v=>local(-254.866,-18.381,.12861,46.05,v)
   const gate=(v,u=0)=>local(244.734,-12.6,.0764,u,v)
   const bridge=u=>local(623.41,-407.45,.1571,u,0)
   const routes=[
    ['老校门',gate(-9),gate(9),2],
    ['门柱',gate(-9,3.02),gate(9,3.02),2,'老校门'],
    ['自动化',auto(36),auto(8),2],
    ['自动化顶梁',auto(36),auto(8),6,'学科3'],
    ['东柱廊',east(-8),east(8),3],
    ['文达',[316,-187.5],[347,-191.5],-7.6],
    ['文畅',[379,-9.6],[406,1],-8],
    ['桥面拱起',bridge(-11),bridge(11),-8.3,'聚贤桥'],
    ['聚贤桥',bridge(-11),bridge(11),-6.4],
    ['赛场入口',[54,-77],[54,-94],4],
    ['东苑',[650,-100],[680,-100],-6],
    ['围墙',[1012,-263],[1030,-263],-9,'围墙'],
    ['宿舍连廊',[-842,-23],[-789,-23],3,'WY6-7'],
    ['宿舍间',[-770,-45],[-770,22],3],
    ['方鼎',[-247,51],[-247,41],1.6,'LIB-SOUTH']
   ]
   return routes.map(([name,[x,z],[a,b],y,expect])=>{
     f.reset();f.p.set(x,y,z);f.yaw=Math.atan2(x-a,z-b)
     const length=Math.hypot(a-x,b-z),keys=new Set(['KeyW','ShiftLeft'])
     const inside=f.world.contact(f.p,.48)?.name
     let hit='',ms=0
     for(let i=0;i<Math.ceil(length/2.4)+3;i++){
       f.update(.1,keys);ms+=f.cost
       if(f.hit){hit=f.hit.name;break}
       if(Math.hypot(f.p.x-x,f.p.z-z)>=length-.01)break
     }
     return [name,inside||'-',hit||'-',f.p.toArray().map(v=>v.toFixed(1)).join(','),f.altitude.toFixed(2),ms.toFixed(2),!inside&&Number.isFinite(f.altitude)&&(expect?hit.includes(expect):!hit&&Math.hypot(f.p.x-x,f.p.z-z)>=length-.01)]
   })
 })
 console.table(rows)
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 await p.keyboard.press('b')
 await p.evaluate(()=>{flight.p.set(-247,1.6,49);flight.pitch=0})
 await p.keyboard.down('w')
 await p.waitForFunction(()=>document.querySelector('#info').textContent.includes('LIB-SOUTH'),null,{timeout:5000})
 await p.screenshot({path:'../.work/stage4/debug.jpg'})
 await p.keyboard.press('n')
 await p.waitForFunction(()=>flight.p.z<43,null,{timeout:5000})
 await p.keyboard.up('w')
 assert(await p.evaluate(()=>flight.free&&flight.debug&&!document.querySelector('#info').hidden))
 await p.keyboard.press('r')
 assert(await p.evaluate(()=>!flight.free))
 const checks=await p.evaluate(()=>{
   const f=flight
   f.reset()
   for(let i=0;i<700;i++)f.update(1/60,new Set(['KeyW']))
   const slide=Math.abs(f.p.x+247)>1&&f.p.z>0&&f.p.z<5&&!f.world.blocked(f.p)
   f.update(.1,new Set(['Space']))
   const hover=f.velocity.length()===0
   f.reset()
   f.p.set(330,-8,-189.1);f.landing=true
   for(let i=0;i<150;i++)f.update(1/60,new Set())
   return [slide,hover,!f.landing&&f.altitude<.6&&f.p.y<-10]
 })
 assert.deepEqual(checks,[true,true,true])
 assert(rows.every(row=>row.at(-1)))
}finally{await browser.close()}
