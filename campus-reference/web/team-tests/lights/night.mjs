// Run with Node 24 in web/. Uses actual E12 metadata and material names.
// The node meshes are stand-ins for glTF primitive siblings. No GPU is used.
import assert from 'node:assert/strict'
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import * as T from 'three'
import {isolateParkedPanes} from '../../src/lighting/parked.ts'
import {isPaving,isRoom} from '../../src/lighting/surfaces.ts'

const heads=JSON.parse(readFileSync(new URL('../../src/explore/lamps.json',import.meta.url)))
registerHooks({
  resolve(specifier,context,next){
    if(/^\.\.\/(lighting\/(pair|surfaces)|lod\/grove)$/.test(specifier))specifier+='.ts'
    if(specifier==='./lamps.json')return {url:'data:text/javascript,export default '+JSON.stringify(heads),shortCircuit:true}
    return next(specifier,context)
  }
})
const {lanterns,skyMix,seconds,localLight,setSurface}=await import('../../src/explore/light.ts')
const data=JSON.parse(gunzipSync(readFileSync(new URL('../../../../campus-lite/campus.bin',import.meta.url))))
const model=JSON.parse(data.doc)
const materials=model.materials.map(m=>new T.MeshStandardMaterial({name:m.name}))
const geo=new T.BufferGeometry()
const nodes=model.nodes.map(n=>{
  const g=new T.Group()
  for(const p of model.meshes[n.mesh].primitives)g.add(new T.Mesh(geo,materials[p.material]))
  return g
})
const parked=isolateParkedPanes(nodes,model)
const panes=nodes.flatMap(n=>n.children).filter(m=>m.material.userData.surfaceRole==='parked-pane')
const rooms=nodes.flatMap(n=>n.children).filter(m=>m.material.name==='D10 pane')
assert.equal(parked.changed,111)
assert.equal(parked.variants,1)
assert.equal(panes.length,111)
assert.equal(rooms.length,54)
assert(panes.every(m=>m.material.emissiveIntensity===0))
for(const id of [1491,3475])assert(nodes[id].children.some(m=>panes.includes(m)))
for(const [i,node] of nodes.entries()){
  const mesh=model.meshes[model.nodes[i].mesh]
  const expected=mesh.name.startsWith('D10 · 停靠轿车 ')
  assert.equal(node.children.some(m=>panes.includes(m)),expected)
}
for(const n of ['D10 rear lamp','D10 rubber','D10 roofglass','E12 gallery glass','unlisted glass','D10 blue paint','D10 aquabin'])assert(!isRoom(n))
for(const n of ['D10 tile','Timber','D10 chalk panels','NUIST_Wall_Tile','E5 · 朱红木栏'])assert(!isPaving(n))
for(const n of ['NUIST_VWalk','Yellow11','NUIST_VTarmac','E12 bank timber'])assert(isPaving(n))

const road=materials.find(m=>m.name==='NUIST_VTarmac')
const car=panes[0].material,windowMat=rooms[0].material
localLight(new Set([road,car,windowMat]))
function compile(m){
  const shader={...T.ShaderLib.standard,uniforms:{}}
  m.onBeforeCompile(shader)
  return shader
}
const lane=compile(road)
assert(!compile(car).fragmentShader.includes('float awakeE'))
assert(compile(windowMat).fragmentShader.includes('float awakeE'))
assert.notEqual(car.customProgramCacheKey(),windowMat.customProgramCacheKey())
assert(lane.fragmentShader.includes('eBulb[i].w'))
const u=lane.uniforms
setSurface(1,1,.8,[new T.Vector4(1,2,.6,.73)],23)
assert.equal(u.eHour.value,23)
assert.deepEqual(u.eHit.value[0].toArray(),[1,2,.6,.73])
setSurface(0,.7,.4)
assert.deepEqual(u.eWater.value.toArray(),[0,.7,.4])
assert(u.eHit.value.every(v=>v.w===0))

const scene=new T.Scene(),eye=new T.PerspectiveCamera(62,1.6,.05,1000)
const select=lanterns(scene)
const points=scene.children.filter(p=>p.isPointLight)
assert.equal(points.length,2)
const glow=scene.children.find(p=>p.isMesh)
assert(glow.material.vertexShader.includes('length(locationE-cameraPosition)'))
skyMix.value.set(1,0,0,0)
// Track linear diffuse irradiance estimates at the fixed ground directly below
// two fixtures. No shadows, ambient light, exposure or screen-space measurements.
const probes=[48,52].map(i=>{
  const [x,y]=heads[i],pool=u.eLamp.value.image
  const address=2*(Math.floor(x+pool.width/2)+Math.floor(-y+pool.height/2)*pool.width)
  return {p:new T.Vector3(x,0,-y),base:.955*pool.data[address]/255,last:0,peak:0}
})
let prev=[],transfers=0,maxDelta=0
function frame(x,z,turn=false){
  eye.position.set(x,1.6,z)
  eye.rotation.y=turn?Math.PI:0
  seconds.value+=1/60
  select(eye)
  for(const mark of probes){
    let linear=mark.base
    for(const src of points){
      const d=mark.p.distanceTo(src.position)
      const falloff=Math.max(0,1-(d/src.distance)**4)**2
      linear+=src.intensity*falloff*Math.max(0,src.position.y)/(Math.PI*d**3)
    }
    if(mark.last)mark.peak=Math.max(mark.peak,Math.abs(linear/mark.last-1))
    mark.last=linear
  }
  const ids=points.map(p=>p.userData.lampId)
  assert(ids[0]===-1||ids[0]!==ids[1])
  prev=points.map((p,i)=>{
    const id=ids[i],w=u.eBulb.value[i].w
    if(id===-1)assert.equal(w,0)
    else{
      const [x,y,z,kind]=heads[id]
      assert.deepEqual(p.position.toArray(),[x,z-.16,-y])
      assert.deepEqual(u.eBulb.value[i].toArray().slice(0,3),p.position.toArray())
      assert.equal(p.intensity,[17.3,42.6,5.72,9.4][kind]*w)
    }
    if(prev.length){
      if(id!==prev[i].id){
        assert(prev[i].w===0||w===0)
        transfers++
      }
      maxDelta=Math.max(maxDelta,Math.abs(w-prev[i].w))
    }
    return {id,w}
  })
}
for(let i=0;i<60;i++)frame(-768,-17.6,i>=30)
assert.equal(prev[0].id,48)
assert.equal(prev[1].id,52)
for(let n=0;n<5;n++){
  for(let k=0;k<=1150;k++)frame(-768,-17.6+k*.06)
  for(let k=1150;k>=0;k--)frame(-768,-17.6+k*.06,true)
}
assert(transfers>10)
assert(maxDelta<.12)
assert(probes.every(p=>p.peak<.05))
skyMix.value.setScalar(0)
select(eye)
assert(points.every(p=>p.intensity===0))
assert(u.eBulb.value.every(v=>v.w===0))
assert(!glow.visible)
console.log({heads:heads.length,parked,retained:rooms.length,transfers,maxDelta,estimates:probes.map(p=>p.peak),frames:60+5*2302})
if(process.argv[2]){
  const {openSync,readSync,closeSync}=await import('node:fs')
  const fd=openSync(process.argv[2],'r')
  const header=Buffer.alloc(20)
  assert.equal(readSync(fd,header),20)
  assert.equal(header.toString('ascii',0,4),'glTF')
  const raw=Buffer.alloc(header.readUInt32LE(12))
  assert.equal(readSync(fd,raw),raw.length)
  closeSync(fd)
  const gltf=JSON.parse(raw.toString())
  const mats=gltf.materials.map(m=>new T.MeshStandardMaterial({name:m.name}))
  const sceneNodes=gltf.nodes.map(n=>{
    const g=new T.Group()
    for(const p of gltf.meshes[n.mesh]?.primitives??[])g.add(new T.Mesh(geo,mats[p.material]))
    return g
  })
  const result=isolateParkedPanes(sceneNodes,gltf)
  console.log('Full GLB metadata',gltf.nodes.length,result)
  assert.equal(result.changed,111)
}
