// Local camera check. No video frames are accessed by the web application.
// node dual-view.mjs camera-list output-folder [width] [warmup]
import {chromium} from 'playwright-core'
import {readFileSync,mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {staged} from './staged.mjs'
const [spec='views',tag='before',width='1280',warm='3']=process.argv.slice(2)
assert([spec,tag].every(s=>/^[a-zA-Z0-9_-]+$/.test(s)))
const folder=['routes','evening'].includes(process.argv[8])?process.argv[8]:'dual'
const dir='../.work/'+folder+'/',out=dir+tag+'/'
mkdirSync(out,{recursive:true})
const shots=JSON.parse(readFileSync(dir+spec+'.json'))
const candidate=process.argv[6]==='main'?null:process.argv[6]
assert(!candidate||/^[a-zA-Z0-9]+$/.test(candidate))
const assets=candidate?dir+candidate+'/public/':'public/'
const source=JSON.parse(readFileSync(assets+'campus.json')).source
const w=Number(width),h=spec==='marks'?Math.round(w*910/1920):w*9/16
assert(Number.isInteger(h)&&w>=480&&w<=2560)
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
const {server,base}=await staged(candidate,folder)
try{
 const p=await browser.newPage({viewport:{width:w,height:h}})
 if(candidate){
   p.on('requestfailed',r=>console.log('failed',r.url().slice(0,130),r.failure()))
 }
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(0,300));console.warn(m.text().slice(0,300))}})
 await p.route('**/dual.html*',r=>r.fulfill({contentType:'text/html',body:'<!doctype html><body style="margin:0"></body>'}))
 await p.goto(base+'/dual.html?'+(process.argv[7]||''))
 const init=await p.evaluate(async()=>{
   const [{graphics},{campus},{Flight}]=await Promise.all([import('/src/render.ts'),import('/src/campus.ts'),import('/src/flight.ts')])
   const {renderer,draw,scene,quality,camera,climate}=graphics()
   const {root,world,lod,source}=await campus(()=>{})
   scene.add(root)
   const f=new Flight(world)
   quality('1.5')
   const canvas=renderer.domElement,gl=renderer.getContext()
   const vendor=gl.getExtension('WEBGL_debug_renderer_info')
   window.capture=async({pose,n})=>{
     const [x,y,z,bearing,pitch,roll=0,fov=51]=pose
     if(pose.length>=9){climate.hour=pose[7];climate.weather=['sun','cloud','rain','storm'][pose[8]]}
     const r=Math.PI/180
     f.p.set(x,z,-y)
     f.yaw=-bearing*r;f.pitch=pitch*r;f.roll=roll*r;f.velocity.set(0,0,0)
     camera.fov=fov
     camera.updateProjectionMatrix()
     for(let j=0;j<n;j++)draw(f,false,1/30,lod)
     const img=canvas.toDataURL('image/jpeg',.977).split(',')[1]
     if(gl.isContextLost())throw Error('WebGL context lost')
     const {triangles,calls}=renderer.info.render
     return {img,triangles,calls,memory:renderer.info.memory}
   }
   return {source,gpu:vendor?gl.getParameter(vendor.UNMASKED_RENDERER_WEBGL):null,actual:[canvas.width,canvas.height]}
 })
 assert.equal(init.source,source)
 const results={}
 console.log(tag,init)
 for(const [key,pose] of Object.entries(shots)){
   assert(/^[a-zA-Z0-9_-]+$/.test(key)&&pose.every(Number.isFinite))
   const {img,...stats}=await p.evaluate(x=>window.capture(x),{pose,n:+warm})
   assert.deepEqual(errors,[])
   const jpeg=Buffer.from(img,'base64')
   assert(jpeg.length>1400)
   writeFileSync(out+key+'.jpg',jpeg)
   results[key]={...stats,pose}
 }
 writeFileSync(out+spec+'.json',JSON.stringify({...init,results},null,1))
 console.log('OK',Object.keys(results).length)
}finally{server?.close();await browser.close()}

