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
   const met=v=>local(593.95276,-188.63971,.14543828,-1,v)
   const planter=(side,v)=>local(593.95276,-188.63971,.14543828,-1+side*12.26,v)
   const wen=u=>local(458.456787,-86.760605,.164898708,u,0)
   const routes=[
    ['盘城新街桥面',[333,-189],[326,-205],1.78],
    ['气象楼前庭',met(-60),met(-27),-8.3],
    ['文德楼入口',wen(62),wen(31),-8.3],
    ['文园支路',[-814, -113],[-814,-125],1.7],
    ['老校门',gate(-9),gate(9),2],
    ['门柱',gate(-9,3.02),gate(9,3.02),2,'老校门'],
    ['自动化',auto(36),auto(8),2],
    ['自动化顶梁',auto(36),auto(8),6,'学科3'],
    ['东柱廊',east(-8),east(8),3],
    ['文达',[316,-187.5],[347,-191.5],-7.6],
    ['文畅',[379,-9.6],[406,1],-8],
    ['桥面拱起',bridge(-11),bridge(11),-8.3,'聚贤桥'],
    ['聚贤桥',bridge(-11),bridge(11),-6.4],
    ['聚贤桥南栏',bridge(0),local(623.41,-407.45,.1571,0,-3),-7.02,'聚贤桥 · 石栏与题名板'],
    ['桥下既有实体',[625,-401],[623,-410],-9,'聚贤桥'],
    ['群英河低飞',[628,-390],[637,-355],-9.15],
    ['西岸护栏',[620,-390],[614,-390],-9.22,'西岸护栏'],
    ['西岸步道',[613.3,-390],[618.7,-370],-8.3],
    ['平台横索',[636,-333],[630,-333],-9.25,'平台'],
    ['赛场入口',[54,-77],[54,-94],4],
    ['东苑',[650,-100],[680,-100],-6],
    ['围墙',[1012,-263],[1030,-263],-9,'围墙'],
    ['宿舍连廊',[-842,-23],[-789,-23],3,'WY6-7'],
    ['宿舍间',[-770,-45],[-770,22],3],
    ['方鼎',[-247,51],[-247,41],1.6,'LIB-SOUTH']
   ]
   for(const side of [-1,1]){
     routes.push([side<0?'南阶西池':'南阶东池',planter(side,-26),planter(side,-19),-9.2,'南阶双侧花池'])
     for(const v of [-21,-19,-17,-15]){
       const [x,z]=planter(side,v)
       const h=f.world.ground(x,z,-5)
       if(!Number.isFinite(h)||Math.abs(h-(-10+.475+(v+22.14)*3/7))>.01)
         throw Error('花池坡面 '+[side,v,h])
       const [u,w]=local(593.95276,-188.63971,.14543828,-1+side*11.18,v)
       const cheek=f.world.ground(u,w,-5)
       if(!Number.isFinite(cheek)||Math.abs(cheek-(-10+.18+(v+22.15)*3.74/8.15))>.012)
         throw Error('翼墙连续性 '+[side,v,cheek])
     }
   }
   routes.push(['友谊林路侧',[401,-77],[394,-110],-8.35],
               ['气象楼阶前横穿',planter(-1,-24),planter(1,-24),-8.3])
   const north=(u,v)=>local(382.7,-433.5,Math.PI/15,u,v)
   const deck=(u,v)=>local(630.56,-333,-74.7*Math.PI/180,u,v)
   routes.push(['南阶门前',met(-26),met(-12),-4.7,'南阶 · 栅顶'],
               ['文德楼门前',wen(29),wen(13),-4.7,'文德楼 · 门前'],
               ['前庭支路',[573,-106],[526,-98],-8.3],
               ['北门机动车道',north(7,-6),north(7,6),-8.2],
               ['北门取餐',north(-13,-5),north(-13,0),-8.8,'智能外卖柜'],
               ['平台侧栏',deck(0,2),deck(7,2),-9.27,'平台木栏'],
               ['河面下切',[628,-390],[637,-355],-10.60])
   const gym=(x,y)=>local(808.443,-339.057,.1592,x,y)
   const studio=(x,y)=>local(-529.67,275.12,.14231,x,y)
   routes.push(['体育馆南阶前',gym(-14,-10),gym(14,-10),-8.3],
               ['体育馆雨棚下',gym(0,-10),gym(0,-3),-2.9],
               ['体育馆雨棚前沿',gym(0,-10),gym(0,-3),-1.5,'体育馆 · 南幕墙'],
               ['见山园临水馆南墙',studio(0,-36),studio(0,-28),2,'JS-W'],
               ['图书馆西翼南窗',local(-254.866,-18.381,.12861,-35,-42),
                 local(-254.866,-18.381,.12861,-35,-32),7,'图书馆 · 南翼'])
   for(const [point,start,end,top] of [[met,-22.2,-14.72,-6.35],[wen,25.7,16.3,-6.4]]){
     let previous,steps=0
     for(let i=0;i<=240;i++){
       const [x,z]=point(start+(end-start)*i/240)
       const h=f.world.ground(x,z,-5.8)
       if(!Number.isFinite(h)||h<previous-.005||h>previous+.205)throw Error('台阶断面 '+[x,z,h])
       if(h>previous+.08)steps++
       previous=h
     }
     if(steps!==19||Math.abs(previous-top)>.01)throw Error('台阶级数或平台 '+[steps,previous])
   }
   for(const [label,point,start,end] of [['气象楼',met,-61,-22.2],['文德楼',wen,26,63]]){
     let maxStep=0,previous
     for(let i=start;i<end;i+=.05){
       const [x,z]=point(i)
       const ground=f.world.ground(x,z,-8.9)
       if(!Number.isFinite(ground)||ground< -10.01||ground> -9.89)
         throw Error([label,i,ground].join(' '))
       if(previous!==undefined)maxStep=Math.max(maxStep,Math.abs(previous-ground))
       previous=ground
     }
     if(maxStep>.021)throw Error(label+' 接缝 '+maxStep)
     const [x,z]=point((start+end)/2)
     f.reset();f.p.set(x,-7,z);f.landing=true
     for(let i=0;i<120;i++)f.update(1/60,new Set())
     if(f.landing||Math.abs(f.altitude-.48)>.01)throw Error(label+' 降落失败')
   }
   // The former back edge of the deck is now on a stair nosing. The landing
   // sphere touches the next riser before its centre reaches flat-ground height.
   if(Math.abs(f.world.ground(630.56,-333)+9.506)>.005)throw Error('平台梯级')
   f.reset();f.p.set(630.56,-6.506,-333);f.landing=true
   for(let i=0;i<120;i++)f.update(1/60,new Set())
   if(f.landing||f.altitude<.47||f.altitude>.53||f.world.blocked(f.p))throw Error('梯级降落')
   for(const [x,z,height] of [[628,-390,-11.43],[623.41,-407.45,-7.88],[...deck(0,2),-9.84],[617.9,-370,-8.921]]){
     if(Math.abs(f.world.ground(x,z)-height)>.005)throw Error('河桥地表 '+[x,z,f.world.ground(x,z)])
     f.reset();f.p.set(x,height+3,z);f.landing=true
     for(let i=0;i<120;i++)f.update(1/60,new Set())
     if(f.landing||Math.abs(f.altitude-.48)>.01)throw Error('河桥降落 '+[x,z,f.altitude])
   }
   return routes.map(([name,[x,z],[a,b],y,expect])=>{
     f.reset();f.p.set(x,y,z);f.yaw=Math.atan2(x-a,z-b)
     const length=Math.hypot(a-x,b-z),keys=new Set(['KeyW'])
     const inside=f.world.contact(f.p,.48)?.name
     let hit='',ms=0
     for(let i=0;i<Math.ceil(length/(f.speed*.1))+3;i++){
       const remaining=length-Math.hypot(f.p.x-x,f.p.z-z)
       f.update(Math.min(.1,remaining/f.speed),keys);ms+=f.cost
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
 await p.evaluate(()=>{flight.reset();flight.p.set(-247,1.6,49);flight.pitch=0})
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
   f.update(.1,new Set(['KeyF']))
   const hover=f.velocity.length()===0
   f.reset()
   f.p.set(330,-8,-189.1);f.landing=true
   for(let i=0;i<150;i++)f.update(1/60,new Set())
   return [slide,hover,!f.landing&&f.altitude<.6&&f.p.y<-10]
 })
 assert.deepEqual(checks,[true,true,true])
 assert(rows.every(row=>row.at(-1)))
}finally{await browser.close()}
