// Local reference only. Keep public captures outside source control.
import {createRequire} from 'node:module'
import {mkdirSync,writeFileSync} from 'node:fs'
const {chromium}=createRequire(new URL('../../web/package.json',import.meta.url))('playwright-core')
const dest='references/校园实景/西苑/06_北门与文园/公开参考/'
mkdirSync(dest,{recursive:true})
const browser=await chromium.launch({channel:'chrome'})
try{
 for(const n of [340,334,396]){
  const p=await browser.newPage({viewport:{width:1600,height:1000}})
  const url='https://map.nuist.edu.cn/qj/nxd'+n+'/index.html'
  try{
   await p.goto(url,{waitUntil:'domcontentloaded',timeout:22000})
   await p.waitForFunction(()=>window.pano?.getPan!==undefined,null,{timeout:10000})
   await p.waitForTimeout(4000)
   const initial=await p.evaluate(()=>pano.getPan())
   const rows=[]
   for(const a of [0,75,150,225,300]){
    await p.evaluate(x=>{pano.setPan(x);pano.setTilt(5);pano.setFov(78)},initial+a)
    await p.waitForTimeout(1400)
    const pose=await p.evaluate(()=>[pano.getPan(),pano.getTilt(),pano.getFov(),pano.getFovMode?.()])
    const file='nxd'+n+'-'+a+'.jpg'
    rows.push({url,file,pose})
    console.log(n,a,pose)
    await p.screenshot({path:dest+file,quality:95})
   }
   writeFileSync('.work/six/nxd'+n+'.json',JSON.stringify(rows))
  } catch(e){console.error(n,e.message)}
  await p.close()
 }
}finally{await browser.close()}
