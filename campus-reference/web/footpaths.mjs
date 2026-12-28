// Walking and two-way stair regressions in the browser, using the exact player collision code.
import {chromium} from 'playwright-core'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {staged} from './staged.mjs'
const candidate=process.argv[2]||'main'
const dir='../.work/evening/'
mkdirSync(dir,{recursive:true})
const input=JSON.parse(readFileSync('../data/reconstruction/evening/walk.json'))
const {server,base}=await staged(candidate==='main'?null:candidate,'evening')
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
  const p=await browser.newPage()
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.route('**/foot.html*',r=>r.fulfill({contentType:'text/html',body:'<body></body>'}))
  await p.goto(base+'/foot.html'+(candidate==='lite'?'?lite':''))
  const results=await p.evaluate(async other=>{
    const [{campus},{Footing},{first,second}]=await Promise.all([import('/src/campus.ts'),import('/src/explore/motion.ts'),import('/src/explore/path.ts')])
    const {world,fleet,source}=await campus(()=>{})
    const trace=new Footing(world)
    const notes=[]
    const fmt=p=>p.toArray().map(n=>+n.toFixed(3))
    function check(name,list,reverse){
      const path=reverse?list.slice().reverse():list
      let distance=0,tests=0,maxRise=0,totalRise=0,last
      const errors=[]
      const log=(i,k,...rest)=>{if(errors.length<10)errors.push([i,k,...rest])}
      const reset=(i)=>{
        const [x,z]=path[i],start=trace.find(x,z,x>335&&x<390?-7:1.34,1)
        if(!start){log(i,'spawn');return false}
        trace.place(start)
        return true
      }
      let failed=!reset(0)
      for(let i=1;i<path.length;i++){
        if(failed&&!reset(i-1))continue
        failed=false
        const [x,z]=path[i]
        const initial=trace.p.clone()
        const length=Math.hypot(x-initial.x,z-initial.z)
        const n=Math.ceil(length/.096)
        for(let j=0;j<n;j++){
          const old=trace.p.clone()
          const dx=(x-trace.p.x)/(n-j),dz=(z-trace.p.z)/(n-j)
          if(!trace.advance(dx,dz)||Math.hypot(dx,dz)>.159){
            const next=world.surface(old.x+dx,old.z+dz,old.y+.224)
            log(i,fmt(old),trace.hit?.name||next.material,+next.height.toFixed(3))
            failed=true
            break
          }
          if(trace.p.distanceTo(old)>.281){failed=true;log(i,'jump',fmt(old));break}
          distance+=old.distanceTo(trace.p)
          totalRise+=Math.abs(trace.p.y-old.y)
          maxRise=Math.max(maxRise,Math.abs(trace.p.y-old.y))
          tests++
        }
      }
      notes.push({name,reverse,tests,metres:+distance.toFixed(3),maxRise:+maxRise.toFixed(3),totalRise:+totalRise.toFixed(3),errors})
    }
    for(const [name,path]of Object.entries({first,second,...other}))for(const reverse of [false,true])check(name,path,reverse)
    return {notes,source,vehicles:fleet.vehicles.length,unbound:fleet.vehicles.filter(v=>!v.remove.length).length}
  },input)
  console.log('tested',results.vehicles,results.unbound)
  for(const n of results.notes)console.log(n.name,n.reverse,n.metres,n.maxRise,JSON.stringify(n.errors.slice(0,4)))
  writeFileSync(dir+'walk-'+candidate+'.json',JSON.stringify(results,null,2))
  assert.deepEqual(errors,[])
  assert(!results.unbound&&results.vehicles>=218)
  assert(results.notes.every(n=>n.tests>0&&!n.errors.length))
}finally{await browser.close();server?.close()}
