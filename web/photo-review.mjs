import {chromium} from 'playwright-core'
import {mkdirSync,readFileSync} from 'node:fs'
const dir='../.work/photo/'+(process.argv[2]||'check')
mkdirSync(dir,{recursive:true})
const b=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
const p=await b.newPage({viewport:{width:1920,height:1080}})
p.on('pageerror',e=>console.log(e.message))
p.on('console',m=>{if(m.type()==='error')console.log(m.text())})
await p.goto('http://localhost:5173/?east=met'+(process.argv[4]==='autumn'?'&season=autumn':''))
await p.waitForSelector('#start:enabled',{timeout:60000})
await p.click('#start')
await p.waitForSelector('main',{state:'hidden',timeout:5000})
console.log(await p.evaluate(()=>{let g=renderer.getContext();return g.getParameter(g.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}))
const views=process.argv[2]==='west'
  ?Object.fromEntries(JSON.parse(readFileSync('src/west.json','utf8')).map(v=>[v.id,v]))
  :JSON.parse(readFileSync('../references/review-catalog.json','utf8')).views
for(let [id,{pose}] of Object.entries(views)){
if(process.argv[3]&&!process.argv[3].split(',').includes(id))continue
await p.evaluate(([x,y,z,yaw,pitch])=>{flight.reset();flight.p.set(x,y,z);Object.assign(flight,{yaw,pitch})},pose)
await p.waitForTimeout(950)
console.log(id,await p.evaluate(async()=>{let t=()=>new Promise(requestAnimationFrame),a=await t(),s=a,r=[];for(let i=0;i<90;i++){let n=await t();r.push(n-a);a=n}let {calls,triangles}=renderer.info.render;return [(a-s)/90,Math.round(90000/(a-s)),r.sort((x,y)=>x-y)[85],calls,triangles,Math.round(performance.memory.usedJSHeapSize/1e6),flight.world.blocked(flight.p),flight.altitude.toFixed(2)].join(' ')}))
await p.screenshot({path:dir+'/'+id+'.jpg',quality:94})
}
}finally{await b.close()}