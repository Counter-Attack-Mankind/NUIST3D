// Node 24+, no WebGL context. Run from the web directory.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {FrameMeter, summarizeFrames} from '../../src/renderperf/frame-meter.ts'
import {RenderBudget} from '../../src/renderperf/budget.ts'
import {assessRoute} from '../../src/renderperf/acceptance.ts'
import {FrameProbe} from '../../src/renderperf/probe.ts'
import {Daylight} from '../../src/renderperf/light.ts'

// Optional existing Three r188 checkout for a dependency-free worktree.
const three = process.argv[2] && pathToFileURL(resolve(process.argv[2])).href
registerHooks({
  resolve(name, context, next) {
    if (three && name === 'three') return {url:three, shortCircuit:true}
    if (name === './sky' && context.parentURL.endsWith('/renderperf/environment.ts'))
      return next('./sky.ts', context)
    return next(name, context)
  }
})
const T = await import('three')
const {prepareEnvironment} = await import('../../src/renderperf/environment.ts')
const {LampPair} = await import('../../src/lighting/pair.ts')
const close = (x,y,tol=1e-8) => assert.ok(Math.abs(x-y) <= tol, x+' vs '+y)

function sample(fps) {
  const meter = new FrameMeter()
  for (let i=0; i<=fps*42; i++) {
    const result = meter.tick(i*1000/fps)
    if (result) {
      close(result.averageFPS, fps)
      assert.ok(result.durationMs >= 30000)
      assert.equal(result.rawMs.length, result.intervals)
      assert.equal(meter.tick(99999), undefined)
      return result
    }
  }
  assert.fail('Missing sample')
}
const review = {visualPass:true, stable:true}
for (const fps of [60,90,120]) {
  const run = sample(fps)
  const threeRuns = [run, sample(30), run]
  assert.equal(assessRoute(fps, threeRuns, review).status, 'pass')
  assert.equal(assessRoute(fps, threeRuns).status, 'unverified')
  assert.equal(assessRoute(fps, threeRuns, {...review, displayLimit:true}).status, 'unverified')
  assert.equal(assessRoute(fps, threeRuns, {...review, stable:false}).status, 'fail')
  assert.equal(assessRoute(fps, threeRuns, {...review, visualPass:false}).status, 'fail')
  const slower = sample(fps-.06)
  assert.equal(assessRoute(fps, [slower, slower, run], review).status, 'fail')
  assert.equal(assessRoute(fps, threeRuns, {...review, baselineP95Ms:2}).regression, true)
  assert.throws(() => assessRoute(fps, [run, run]))
}
const outliers = summarizeFrames([...Array(3800).fill(10),...Array(200).fill(30),125])
assert.equal(outliers.over100,1)
assert.deepEqual(assessRoute(60,Array(3).fill(outliers),review).failures,['p95Ms','p99Ms'])
const interrupted = new FrameMeter()
interrupted.tick(0)
interrupted.tick(10000)
interrupted.invalidate()
assert.equal(interrupted.tick(42000), undefined)
assert.throws(() => {const m=new FrameMeter();m.tick(1);m.tick(1)})
console.log('PASS meter, target medians, 59.94, P95/P99, invalidation and missing evidence')

function replay(ms) {
  const b = new RenderBudget('auto', true)
  let now = 0
  const trace = []
  b.tick(now)
  for (const dt of ms) if (b.tick(now+=dt)) trace.push([now,b.profile.level,b.profile.scale])
  return trace
}
const slow = Array(900).fill(20)
const fast = Array(5000).fill(10)
assert.deepEqual(replay([...slow, ...fast]), [
  [3000,1,1],[6000,2,1],[9000,3,1],[12000,4,.93],[15000,5,.86],
  [28000,4,.93],[38000,3,1],[48000,2,1],[58000,1,1],[68000,0,1]
])
assert.deepEqual(replay([...Array(149).fill(20),5000,...Array(149).fill(20)]), [])
assert.deepEqual(replay(Array(300).fill([15,18]).flat()), [])
for (const [target,level] of [[60,0],[90,1],[120,3]]) {
  const b = new RenderBudget(target,false)
  const initial = b.profile
  for (let n=0;n<1000;n++) assert.equal(b.tick(n*25),false)
  assert.equal(b.profile,initial)
  assert.equal(b.profile.level,level)
  assert.equal(b.profile.scale,1)
  assert.equal(b.profile.budgetMs,1000/target)
  b.configure(target,true)
  for (let n=0;n<=150;n++) b.tick(n*20)
  assert.equal(b.profile.level,level+1)
  b.configure(target,false)
  assert.equal(b.profile.level,level)
}
console.log('PASS deterministic replay, 3s/10s hysteresis, interruption, target levels, DPR lock')

const info = {
  memory:{textures:3,geometries:4}, programs:[{}],
  render:{calls:100,triangles:1000}, autoReset:true,
  reset(){this.render.calls=this.render.triangles=0}
}
const probe = new FrameProbe({info})
probe.begin()
assert.equal(info.autoReset,false)
for (const calls of [12,36,71]) {info.render.calls+=calls;info.render.triangles+=10*calls}
const result = probe.end()
assert.equal(info.autoReset,true)
assert.equal(result.calls,119)
assert.equal(result.triangles,1190)
assert.deepEqual(probe.poll(),[])
assert.equal(probe.gpuAvailable,false)
probe.dispose()
let lost=false, available=false, disjoint=false, dropped=0, active=null
const gl = {
  getExtension:()=>({TIME_ELAPSED_EXT:1,GPU_DISJOINT_EXT:2}),
  CURRENT_QUERY:3,QUERY_RESULT_AVAILABLE:4,QUERY_RESULT:5,
  createQuery:()=>({}), getQuery:()=>active, isContextLost:()=>lost,
  beginQuery:(_,q)=>{active=q}, endQuery:()=>{active=null}, deleteQuery:()=>dropped++,
  getParameter:()=>disjoint, getQueryParameter:(_,key)=>key===4?available:3200000
}
info.autoReset=false
const timers = new FrameProbe({info,getContext:()=>gl},true)
timers.begin()
info.render.calls+=4
assert.equal(timers.end().calls,4)
assert.deepEqual(timers.poll(),[])
available=true
assert.deepEqual(timers.poll(),[{frame:1,gpuMs:3.2}])
timers.begin();timers.end();disjoint=true
assert.deepEqual(timers.poll(),[])
disjoint=false
timers.begin();timers.end();lost=true
assert.deepEqual(timers.poll(),[])
lost=false
timers.begin();timers.dispose()
assert.equal(info.autoReset,false)
assert.equal(dropped,4)
console.log('PASS probe counters, mocked unavailable/disjoint/lost GPU queries and cleanup')

const scene = new T.Scene()
const sun = new T.DirectionalLight()
const hemi = new T.HemisphereLight()
const renderer = {toneMappingExposure:1}
const light = new Daylight(new URLSearchParams('fixedExposure=.83'))
const cloudy = new Daylight(new URLSearchParams('fixedExposure=.83&sky=cloud'))
const off = new Daylight(new URLSearchParams('daylight=off&stableShadow=off&shadowBudget=off'))
const intensities = []
for (const [weather, cloud, night, rainRate, storm] of [
  ['sun',0,0,0,0], ['overcast',.92,0,0,0], ['storm',1,0,1,1], ['night',0,1,0,0]
]) {
  const sky={cloud,night,rainRate,storm,glow:0}
  function balance(l,flash,flag){
    sun.intensity=(night?.184:flag?.66:2.05)*(1-.84*cloud)+flash*2.9
    hemi.intensity=(night?.396:(flag?2.04:1.5)+.153*cloud)*(1-.16*rainRate-.12*storm)+flash*1.8
    scene.environmentIntensity=night?.004:.035
    l.apply(scene,renderer,sun,hemi,sky)
    assert.equal(renderer.toneMappingExposure,.83)
    return [sun.intensity, hemi.intensity, scene.environmentIntensity]
  }
  const base = balance(light,0,false)
  assert.ok(base.every(x=>x>0))
  intensities.push([weather,...base.map(x=>Number(x.toFixed(5)))])
  const shifted = balance(cloudy,0,true)
  shifted.forEach((x,i)=>close(x,base[i]))
  const flash = balance(light,.7,false)
  close(flash[0]-base[0],2.9*.7)
  close(flash[1]-base[1],1.8*.7)
}
console.log('PASS fixed exposure, no duplicate attenuation, lightning unchanged', intensities)

Object.assign(sun.shadow.camera,{left:-56,right:56,top:56,bottom:-56,near:1,far:400})
sun.shadow.camera.updateProjectionMatrix()
sun.shadow.mapSize.setScalar(2048)
let maxShift=0
for (const vec of [new T.Vector3(100,150,65),new T.Vector3(-164,86,-11),new T.Vector3(72,101,-157)]) {
  for(let i=0;i<400;i++){
    const anchor = new T.Vector3(-424.7+.012*i,2.5+.1*Math.sin(i),146.9+.01*i)
    const p=anchor.clone()
    light.place(sun,vec,anchor)
    assert.deepEqual(anchor,p)
    maxShift=Math.max(maxShift,sun.target.position.distanceTo(anchor))
    close(sun.position.clone().sub(sun.target.position).distanceTo(vec),0)
    sun.updateMatrixWorld()
    sun.target.updateMatrixWorld()
    sun.shadow.updateMatrices(sun)
    const uv=new T.Vector3().applyMatrix4(sun.shadow.matrix).multiplyScalar(2048)
    close(uv.x,Math.round(uv.x))
    close(uv.y,Math.round(uv.y))
  }
}
assert.ok(maxShift < Math.SQRT2*56/2048)
const origin = new T.Vector3(1.23,4.56,7.89)
off.place(sun,sun.position.clone(),origin)
assert.deepEqual(sun.target.position,origin)
assert.equal(light.refresh(0,.12,false,true),true)
assert.equal(light.refresh(.06,.12,true,false),false)
assert.equal(light.refresh(.12,.12,false,false),true)
assert.equal(light.refresh(.13,.12,false,true),true)
assert.equal(off.refresh(0,.12,true,false),true)
assert.equal(off.refresh(.01,.12,true,false),true)
console.log('PASS 1,200 camera-space texel alignments; max offset (m)',maxShift)

let created=0, disposed=0, inputs=0
const original = T.PMREMGenerator.prototype.fromEquirectangular
T.PMREMGenerator.prototype.fromEquirectangular=function(map){
  assert.equal(map.colorSpace,T.LinearSRGBColorSpace)
  assert.equal(map.type,T.HalfFloatType)
  assert.equal(map.image.data.length,1024)
  const values=Array.from(map.image.data,T.DataUtils.fromHalfFloat)
  assert.ok(values.every(x=>x>0&&x<4))
  assert.ok(Math.max(...values)>1)
  created++
  map.addEventListener('dispose',()=>inputs++)
  const texture=new T.Texture()
  return {texture,dispose(){disposed++}}
}
try {
  const env=prepareEnvironment(renderer,scene)
  const initial=scene.environment
  env.select(.55)
  assert.equal(scene.environment,initial)
  env.select(.8)
  assert.notEqual(scene.environment,initial)
  env.select(.49)
  assert.notEqual(scene.environment,initial)
  for(let n=0;n<1000;n++)env.select(n%2)
  env.select(.3)
  assert.equal(scene.environment,initial)
  env.dispose();env.dispose()
  assert.equal(scene.environment,null)
  assert.deepEqual([created,inputs,disposed],[2,2,2])
} finally {
  T.PMREMGenerator.prototype.fromEquirectangular=original
}
console.log('PASS linear HDR samples, two mocked PMREMs, cache hysteresis, disposal')

const heads=JSON.parse(readFileSync(new URL('../../src/explore/lamps.json',import.meta.url),'utf8'))
const lamps=heads.map(([x,y,z,kind])=>({p:new T.Vector3(x,z,-y),kind}))
const pair=new LampPair()
const eye=new T.Vector3()
const weights=new Map()
let maxDelta=0, peak=0
for (let i=0;i<=2400;i++) {
  const t=i<=1200 ? (i-400)/400 : (2000-i)/400
  eye.lerpVectors(lamps[0].p,lamps[1].p,t)
  eye.y=1.7
  const slots=pair.select(lamps,eye,1/60)
  assert.equal(slots.length,2)
  const next=new Map(slots.filter(s=>s.id>=0).map(s=>[s.id,s.weight]))
  if(i) for (const id of new Set([...next.keys(),...weights.keys()]))
    maxDelta=Math.max(maxDelta,Math.abs((next.get(id)||0)-(weights.get(id)||0)))
  weights.clear()
  for(const [id,w] of next){weights.set(id,w);peak=Math.max(peak,w)}
}
assert.ok(peak>.99 && maxDelta<.12)
console.log('PASS two near lamps, real fixture approach/midpoint/return, max per-frame weight delta',maxDelta)

const control = new LampPair()
let swaps=0, previous
for (let i=0;i<=1400;i++) {
  eye.set(-768,1.6,-17.6+69*(1-Math.cos(i*Math.PI/140))*.5)
  const now=control.select(lamps,eye,1/60).map(s=>({...s}))
  if(previous) for (let k=0;k<2;k++) {
    if(previous[k].id===now[k].id) continue
    swaps++
    assert.ok(previous[k].weight<.00001 || now[k].weight<.00001)
  }
  previous=now
}
assert.ok(swaps>0)
console.log('PASS control/lamps trajectory, no nonzero-to-nonzero slot changes',swaps)

const {isolateParkedPanes}=await import('../../src/lighting/parked.ts')
const metadata = name=>readFileSync(new URL('../../../model/'+name,import.meta.url),'utf8')
const materials=JSON.parse(metadata('materials.json'))
const meshes=metadata('meshes.csv').trim().split(/\r?\n/).filter(row=>row.includes('停靠轿车 ')).map(row=>{
  const [,name,,ids]=row.split(',')
  return {name,primitives:ids.split(' ').map(s=>({material:Number(s)}))}
})
assert.ok(meshes.length>0)
const variants=new Map()
const groups=meshes.map(mesh=>{
  const group=new T.Group()
  for(const {material:id} of mesh.primitives) {
    if(!variants.has(id)) {
      const src=materials[id]
      variants.set(id,new T.MeshStandardMaterial({name:src.name,color:new T.Color().fromArray(src.base),
        roughness:src.roughness,metalness:src.metallic}))
    }
    group.add(new T.Mesh(undefined,variants.get(id)))
  }
  return group
})
const isolated=isolateParkedPanes(groups,{nodes:meshes.map((_,mesh)=>({mesh})),meshes,materials})
assert.deepEqual(isolated,{changed:meshes.length,variants:1})
for(const g of groups) {
  const glass=g.children.map(p=>p.material).find(m=>m.userData.surfaceRole==='parked-pane')
  assert.ok(glass.color.r>0 && glass.color.g>0 && glass.color.b>0)
  assert.equal(glass.emissiveIntensity,0)
  assert.equal(glass.emissive.getHex(),0)
  assert.equal(glass.roughness,.25)
}
console.log('PASS parked-car pane metadata, positive base color, retained roughness and zero emission',isolated)

// Synthetic isolated policy cost. No draw calls or GPU work in this loop.
function exercise(n){
  const controller=new RenderBudget(60,true)
  const direction=new T.Vector3(100,150,65)
  const sky={cloud:0,night:0,glow:0,rainRate:0,storm:0}
  let checksum=0
  const start=performance.now()
  for(let i=0;i<n;i++){
    sky.cloud=(i%900)/900
    scene.environmentIntensity=.035
    sun.intensity=2.05*(1-.84*sky.cloud)
    hemi.intensity=1.5+.153*sky.cloud
    light.apply(scene,renderer,sun,hemi,sky)
    controller.tick(i*20)
    eye.set(-424.7+(i%900)*.01,2.5,146.9)
    if(light.refresh(i*.02,controller.profile.shadowSeconds,true,false))light.place(sun,direction,eye)
    checksum+=sun.target.position.x+scene.environmentIntensity+sun.intensity+hemi.intensity
  }
  assert.ok(Number.isFinite(checksum))
  return performance.now()-start
}
exercise(100000)
const elapsed=Array.from({length:5},()=>exercise(1000000))
console.log('Synthetic policy CPU milliseconds per 1M iterations (no rendering)',elapsed)
