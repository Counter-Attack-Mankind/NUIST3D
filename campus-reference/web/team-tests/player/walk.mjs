import assert from 'node:assert/strict'
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import * as T from 'three'

// Node 24. Only browser-dependent sky uniforms, image decode and the local
// transport are substituted. The actual GLTFLoader, clips and skeleton run.
registerHooks({resolve(specifier,ctx,next){
  if(specifier==='./weather')return {url:'data:text/javascript,export const climate={wet:true}',shortCircuit:true}
  if(specifier==='./light')return {url:'data:text/javascript,export const skyMix={}',shortCircuit:true}
  if(specifier.startsWith('.')&&!specifier.endsWith('.ts')&&ctx.parentURL.endsWith('.ts'))specifier+='.ts'
  return next(specifier,ctx)
}})
globalThis.self=globalThis
globalThis.createImageBitmap=async()=>({width:8,height:8,close(){}})
const base=process.argv[2]
const local=name=>readFileSync(new URL('../../src/assets-local/'+name,import.meta.url))
const names=['student-0.bin','student-1.bin','student-2.bin']
const bytes=base?readFileSync(join(base,'student-fp.glb')):Buffer.concat(names.map(local))
const size=5*1024*1024
const assets=new Map(names.map((name,i)=>[name,bytes.subarray(i*size,(i+1)*size)]))
assets.set('umbrella.bin',base?readFileSync(join(base,'umbrella.glb')):local('umbrella.bin'))
const nativeFetch=globalThis.fetch
globalThis.fetch=async url=>{
  if(url instanceof URL&&url.protocol==='file:'){
    const buf=assets.get(url.pathname.split('/').at(-1))
    assert.ok(buf)
    return new Response(buf)
  }
  return nativeFetch(url)
}
const {Explorer}=await import('../../src/explore/walk.ts')
const {Flight}=await import('../../src/flight.ts')
let ceiling=10,wall=100,ledge=false
const world={
  ground(x){return ledge&&x>.2?-.42:0},
  surface(x,z,y,w,n){n?.set(0,1,0);return {material:'Pavement',height:this.ground(x)}},
  contact(p,r){
    if(p.y+r>ceiling)return {normal:new T.Vector3(0,-1,0)}
    if(p.x+r>wall)return {normal:new T.Vector3(-1,0,0)}
  },
  blocked(p,r=.48){return !!this.contact(p,r)}
}
const flight=new Flight(world)
const scene=new T.Scene()
const fleet={phase:0,pose(){},park(){this.active=null}}
const w=new Explorer(flight,scene,fleet,{playLocal(){}},()=>{})
assert(await w.student.ready)
assert(w.student.loaded)
const model=w.student.root
const bone=name=>model.getObjectByName(name)
const position=name=>bone(name).getWorldPosition(new T.Vector3())
const tick=(keys=[],dt=1/60)=>w.update(dt,new Set(keys))
// Sweep the actual skinned cuffs, not just the wrist anchors. At the
// joint7 pull frame (open=.783889) the original sleeve passed 5 mm from the eye.
assert(w.spawn(0,0,0))
flight.pitch=-.08
const jacket=bone('Studentmale_casualsuit01'),cuffs=[],vertex=new T.Vector3()
const indices=jacket.geometry.attributes.skinIndex
for(let i=0;i<indices.count;i++){
  const name=jacket.skeleton.bones[indices.getX(i)].name
  if(/lowerarm|wrist/.test(name))cuffs.push(i)
}
assert(cuffs.length)
const camera=new T.PerspectiveCamera(75,1440/900,.05,3200)
camera.rotation.x=flight.pitch
let nearest=Infinity,closing=Infinity
for(const opening of [true,false]){
  w.toggleUmbrella()
  for(let i=0;i<=200;i++){
    const dt=(opening?1.8:2)/200
    tick([],i===0?0:dt)
    model.updateMatrixWorld(true)
    jacket.skeleton.update()
    camera.position.copy(flight.p)
    camera.updateMatrixWorld()
    for(const id of cuffs){
      jacket.getVertexPosition(id,vertex).applyMatrix4(jacket.matrixWorld)
      nearest=Math.min(nearest,vertex.distanceTo(flight.p))
      if(!opening&&Math.abs(w.canopyOpen-.783889)<.01){
        closing=Math.min(closing,vertex.distanceTo(flight.p))
        vertex.project(camera)
        if(vertex.z>=-1&&vertex.z<=1)assert(Math.abs(vertex.x)>.25||Math.abs(vertex.y)>.25)
      }
    }
  }
}
console.log({nearest,closing})
assert(nearest>.13&&Number.isFinite(closing)&&closing>.2)
for(const hz of [30,60,120]){
  assert(w.spawn(0,0,0))
  let peak=0,landings=0,at=0
  for(let i=0;i<hz;i++){
    const ground=w.grounded
    tick(['Space','KeyW','ShiftLeft'],1/hz)
    if(!ground&&w.grounded){landings++;at=(i+1)/hz}
    peak=Math.max(peak,w.p.y)
  }
  assert.equal(landings,1)
  assert(Math.abs(at-.527)<1/hz)
  assert(Math.abs(peak-.34)<.001)
  assert(Math.abs(w.p.z+3.59)<1e-6)
  assert.equal(w.verticalVelocity,0)
  tick()
  w.requestJump()
  tick()
  assert(!w.grounded)
  w.requestJump()
  tick()
  assert(w.verticalVelocity<2.31)
  w.reset()
  assert(w.grounded&&w.p.y===0)
  w.toggleUmbrella()
  let driftR=0,driftL=0,clearance=Infinity
  const checkGrip=(s,anchor)=>{
    const q=bone('Straight umbrella').getWorldQuaternion(new T.Quaternion())
    if(s<0)q.multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),1.035))
    const wrist=position(s===1?'wristR':'wristL')
    return wrist.distanceTo(new T.Vector3(s===1?.034:-.03,0,s===1?.078:.09).applyQuaternion(q).add(position(anchor)))
  }
  for(let i=0;i<hz*1.8+1;i++){
    tick(hz===60?['KeyW','ShiftLeft']:[],1/hz)
    // Check the animated cloth against the eye, not just its bind-pose bounds.
    const cloth=bone('Kinematic_canopy'),point=new T.Vector3()
    cloth.updateWorldMatrix(true,false)
    for(let j=0;j<cloth.geometry.attributes.position.count;j++){
      cloth.getVertexPosition(j,point).applyMatrix4(cloth.matrixWorld)
      clearance=Math.min(clearance,point.distanceTo(flight.p))
    }
    assert(w.coverage>=0&&w.coverage<=1)
    if(w.umbrellaStage==='push'||w.umbrellaStage==='held'){
      driftR=Math.max(driftR,checkGrip(1,'Grip_R'))
      if(w.umbrellaStage==='push')driftL=Math.max(driftL,checkGrip(-1,'Slide_L'))
    }
  }
  console.log({hz,peak,at,driftR,driftL,clearance})
  assert(clearance>.08)
  assert.equal(model.getObjectsByProperty('isSkinnedMesh',true).length,3)
  assert.equal(w.coverage,1)
  assert.equal(w.canopyOpen,1)
  assert(bone('Kinematic_canopy').morphTargetInfluences.some(k=>k>.97))
  assert(driftR<.01&&driftL<.01)
  w.toggleUmbrella()
  for(let i=0;i<hz;i++)tick([],1/hz)
  const open=w.canopyOpen
  assert(open>0&&open<1)
  w.toggleUmbrella()
  assert.equal(w.canopyOpen,open)
  tick([],1/hz)
  assert(w.canopyOpen>open)
  w.toggleUmbrella()
  for(let i=0;i<hz*2;i++)tick([],1/hz)
  assert.equal(w.umbrellaStage,'stowed')
  assert(!bone('Straight umbrella').visible)
}
for(let i=0;i<90;i++){
  tick(['KeyD'])
  assert(position('footR').x-position('footL').x>.15)
}
w.reset()
ceiling=1.839
w.toggleUmbrella()
assert(!w.umbrella)
for(let i=0;i<40;i++){
  tick(i===0?['Space']:[])
  assert(w.p.y<.11)
}
assert(w.grounded)
ceiling=10;wall=.5
for(let i=0;i<45;i++)tick(['KeyD','Space'])
assert(w.grounded&&w.p.x<.29)
w.reset()
wall=100;ledge=true
for(let i=0;i<40;i++)tick(['KeyD'])
assert(w.grounded&&w.p.y===-.42)
ledge=false
w.reset()
w.toggleUmbrella()
tick()
w.play(true)
tick(['Space'])
assert(!w.umbrella&&w.grounded&&w.guitar)
w.play(false)
fleet.active={model:0,body:new T.Group()}
tick(['Space','KeyW'])
assert(w.grounded&&w.riding&&flight.velocity.length()===0)
w.fly()
assert(!w.active&&!w.umbrella&&!model.visible&&!w.riding)
console.log('Player transitions OK')
