import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const dir=process.env.RESULTS||'../.work/realism/lighting'
mkdirSync(dir,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const p=await browser.newPage({viewport:{width:1440,height:900}})
const errors=[]
p.on('pageerror',e=>errors.push(String(e)))
p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,500))})
try{
  await p.goto('http://localhost:5193/?pose=-768,1.6,-17.6,0,-.08,0,0&time=22&weather=sun&seed=13&quality=medium&noflash')
  await p.waitForSelector('#start:enabled',{timeout:120000})
  await p.click('#start')
  await p.waitForSelector('main',{state:'hidden'})
  await p.addStyleTag({content:'#hud,header,footer,#radar,#aim,#pause{visibility:hidden!important}'})
  await p.evaluate(()=>{camera.fov=62;camera.updateProjectionMatrix()})
  for(const wx of ['sun','rain']){
    await p.evaluate(sky=>{climate.weather=sky;flight.p.set(-768,1.6,-17.6);flight.yaw=Math.PI},wx)
    await p.waitForTimeout(900)
    await p.screenshot({path:dir+'/'+wx+'.jpg',quality:94})
    const audit=await p.evaluate(async wet=>{
      const lamps=scene.children.filter(c=>c.isPointLight)
      const step=()=>new Promise(r=>requestAnimationFrame(r))
      const dryProbe=camera.clone(),gl=renderer.getContext()
      // An extra fixed downward view separates source changes from motion across a texture.
      dryProbe.position.set(-768,6,-5)
      dryProbe.rotation.set(-Math.PI/2,0,0)
      dryProbe.fov=15;dryProbe.updateProjectionMatrix()
      const sz=20,rgba=new Uint8Array(sz*sz*4)
      const linear=Array.from({length:256},(_,v)=>v<=10?v/3294.6:((v/255+.055)/1.055)**2.4)
      function probe(){
        renderer.setScissor(710,440,sz,sz)
        renderer.setScissorTest(true)
        try{
          renderer.render(scene,dryProbe)
          gl.readPixels(710,440,sz,sz,gl.RGBA,gl.UNSIGNED_BYTE,rgba)
        }finally{renderer.setScissorTest(false)}
        let l=0
        for(let i=0;i<rgba.length;i+=4)l+=.2126*linear[rgba[i]]+.7152*linear[rgba[i+1]]+.0722*linear[rgba[i+2]]
        return l/(sz*sz)
      }
      const swaps=[],hot=[],trace=[]
      let prev,highest=0
      for(let i=0;i<=1400;i++){
        flight.p.z=-17.6+69*(1-Math.cos(i*Math.PI/140))*.5
        flight.yaw=i%280<140?Math.PI:0
        await step()
        const values=lamps.map(l=>[l.userData.lampId,l.intensity])
        const level=wet?null:probe()
        const row={i,z:flight.p.z,values,level}
        if(prev)for(let k=0;k<values.length;k++){
          if(prev.values[k][0]===values[k][0])continue
          const relative=wet?null:Math.abs(level-prev.level)/Math.max(prev.level,.0001)
          swaps.push({...row,k,relative})
          highest=Math.max(highest,relative??0)
          if(prev.values[k][1]>.00001&&values[k][1]>.00001)hot.push(i)
        }
        trace.push(row);prev=row
      }
      return {trace,swaps,highest,hot}
    },wx==='rain')
    writeFileSync(dir+'/'+wx+'.json',JSON.stringify(audit))
    console.log(wx,audit.swaps.length,audit.highest,audit.trace[0],audit.hot)
    assert(audit.swaps.length>0&&audit.hot.length===0)
    if(wx==='sun')assert(audit.trace[0].level>.0001)
  }
  await p.evaluate(()=>{climate.weather='sun';flight.p.set(-416,1.65,-84.2);flight.yaw=.8;flight.pitch=-.19})
  await p.waitForTimeout(900)
  await p.screenshot({path:dir+'/car-0.jpg',quality:95})
  const stats=await p.evaluate(async()=>{
    const materials=new Set()
    scene.traverse(o=>{
      if(o.material?.userData.surfaceRole==='parked-pane')materials.add(o.material)
    })
    const start=performance.now()
    let frames=0,max=0
    while(performance.now()-start<30000){
      await new Promise(r=>requestAnimationFrame(r))
      for(const m of materials)max=Math.max(max,m.emissiveIntensity,m.emissive.r,m.emissive.g,m.emissive.b)
      frames++
    }
    return {frames,materials:materials.size,max,elapsed:performance.now()-start}
  })
  console.log('parked',stats)
  await p.screenshot({path:dir+'/car-30.jpg',quality:95})
  writeFileSync(dir+'/parked.json',JSON.stringify({stats,errors}))
  assert(stats.materials>0&&stats.max===0)
  assert.deepEqual(errors,[])
}finally{await browser.close()}
