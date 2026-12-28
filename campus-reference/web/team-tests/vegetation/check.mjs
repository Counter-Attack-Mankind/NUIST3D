// Node 24, no browser, canvas, renderer or GPU. Optional argv[2] points at the installed node_modules.
import {registerHooks} from 'node:module'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {readFileSync,existsSync} from 'node:fs'
import assert from 'node:assert/strict'

const deps=resolve(process.argv[2]??fileURLToPath(new URL('../../node_modules',import.meta.url)))
registerHooks({resolve(specifier,context,next){
  const external=specifier==='three'?'three/build/three.module.js':
    specifier.startsWith('three/addons/')?specifier.replace('three/addons/','three/examples/jsm/'):
    specifier==='three-mesh-bvh'?'three-mesh-bvh/src/index.js':null
  if(external)return next(pathToFileURL(resolve(deps,external)).href,context)
  if(specifier.startsWith('.')&&!specifier.endsWith('.js')&&!specifier.endsWith('.ts')){
    const file=new URL(specifier+'.ts',context.parentURL)
    if(existsSync(file))return next(file.href,context)
  }
  return next(specifier,context)
}})
const T=await import('three')
const {grass}=await import('../../src/grass.ts')
const {growsGrass}=await import('../../src/vegetation/ground.ts')
const {installPlants}=await import('../../src/vegetation/materials.ts')
const {grove}=await import('../../src/lod/grove.ts')
globalThis.location={search:''}
const p=new T.Vector3(0,1.7,0)
const world={water:()=>-Infinity,surface(x,z,y,water,n){
  n.set(-.12,1,.07).normalize()
  return {height:x*.12-z*.07,material:x<0?'NUIST_Grass':'Track'}
}}
const s=new T.Scene(),tick=grass(s),mesh=s.children[0],stats=mesh.userData.grass
function settle(){
  for(let i=0;i<100;i++){
    tick(p,world,1.7)
    assert(stats.queries<=96)
    if(stats.complete)return
  }
  assert.fail('unbounded warmup')
}
settle()
assert(mesh.count>400)
const matrix=new T.Matrix4()
for(let i=0;i<mesh.count;i++){
  mesh.getMatrixAt(i,matrix)
  const e=matrix.elements
  assert(e[12]<0)
  for(const k of [0,8,12])assert(Math.abs(e[k]*.12-e[k+2]*.07-e[k+1])<1e-6)
}
const before=mesh.instanceMatrix.array.slice(0,mesh.count*16)
tick(p,world,1.7)
assert.equal(stats.queries,0)
p.x=-420;settle();p.x=0;settle()
assert.deepEqual(mesh.instanceMatrix.array.slice(0,mesh.count*16),before)
tick(p,world,15);assert(!mesh.visible)
tick(p,{...world,water:()=>5},1);assert(!mesh.visible)
tick(p,{...world,surface:()=>({material:'NUIST_Grass',height:12})},1)
assert(!mesh.visible)
for(const name of ['Track','Pitch','Walk','Stairs','Water','NUIST_Asphalt','']){
  assert(!growsGrass(name))
}
for(const name of ['中苑 · 春草','E5 · 地被','Grass','052 Grass52','NUIST_Grass'])assert(growsGrass(name))
for(const [search,count] of [['?grass=off',0],['?vegetation=off',3],['?grass=legacy',3],['?grass=low',1]]){
  location.search=search
  const scene=new T.Scene()
  grass(scene)
  assert.equal(scene.children.length,count)
}
location.search=''
const names=['plane_leaves_lod2','ginkgo_bark_0','NUIST_Grass','Walk','D10 gold leaf']
const mats=names.map(name=>{
  const m=new T.MeshStandardMaterial({map:new T.Texture()})
  m.name=name
  m.onBeforeCompile=shader=>{shader.uniforms.prior=true}
  s.add(new T.Mesh(new T.PlaneGeometry(),m))
  return m
})
const loader={load(url){assert(existsSync(new URL(url)));return new T.Texture()}}
installPlants(s,new URLSearchParams(),loader)
installPlants(s,new URLSearchParams(),loader)
for(const m of mats){
  const shader={...T.ShaderLib.standard,uniforms:{}}
  m.onBeforeCompile(shader,null)
  assert(shader.uniforms.prior)
  assert.equal((shader.vertexShader.match(/varying vec3 vgData/g)??[]).length,names.indexOf(m.name)<3?1:0)
  assert.equal(!!shader.uniforms.vgSoil,m.name==='NUIST_Grass')
  assert.equal(!!m.normalMap,names.indexOf(m.name)<2)
}
const geo=new T.BoxGeometry(1,9,1),material=new T.MeshBasicMaterial()
const group=new T.Group(),source=new T.InstancedMesh(geo,material,1)
const models=[geo,geo.clone(),geo.clone()]
const update=grove(group,[{mesh:source,model:models,limit:2}],35,120)
const camera=new T.PerspectiveCamera(75,1,.1,1000)
const radius=new T.Box3().setFromObject(source).getBoundingSphere(new T.Sphere()).radius
for(const [d,tier] of [[150,2],[121,2],[119,1],[36,1],[34,0],[38,0],[39,1],[131,1],[133,2]]){
  camera.position.z=d+radius
  camera.updateMatrixWorld()
  update(camera,1)
  assert.equal(group.children.slice(1,4).findIndex(o=>o.visible),tier)
}
console.log('PASS slope, clearance, switches, deterministic revisit, cache, shader composition, 35/120 m LOD and 10% hysteresis')

// Use campus-lite geometry and collision index unchanged, with placeholder image decoding only.
globalThis.self=globalThis
globalThis.createImageBitmap=async()=>({width:1,height:1,close(){}})
const fetchNative=globalThis.fetch
globalThis.fetch=async(url,...args)=>String(url).startsWith('file:')?
  new Response(readFileSync(new URL(url))):fetchNative(url,...args)
const {compactScene}=await import('../../src/explore/compact.ts')
const {World}=await import('../../src/world.ts')
const {basins}=await import('../../src/basin.ts')
const {data,grid,g}=await compactScene(new URL('../../../../campus-lite/',import.meta.url).href,()=>{})
g.scene.updateMatrixWorld(true)
const water=[]
g.scene.traverse(o=>{if(o.material?.name==='Water')water.push(o)})
const real=new World(data,new Float32Array(grid),await g.parser.getDependencies('node'),basins(water,new T.Texture()))
const surface=real.surface.bind(real)
let calls=0
real.surface=(...args)=>{if(!args[3])calls++;return surface(...args)}
const rows=[]
const trees=g.parser.json.nodes.filter(node=>node.name.startsWith('东苑 · 银杏')||node.name.startsWith('R11 · 文德楼 · 友谊林银杏内排'))
const gaps=trees.map(node=>{
  const [x,y,z]=node.translation
  return y-surface(x,z,y+1).height
})
console.log('Ginkgo origin minus local surface, metres',gaps.length,Math.min(...gaps),Math.max(...gaps),
  'abs > .25 m',gaps.filter(x=>Math.abs(x)>.25).length)
function run(x,z,mode){
  location.search='?grass='+mode+'&treeDetail=off&lawnDetail=off'
  const scene=new T.Scene(),frame=grass(scene)
  p.set(x,real.ground(x,z,80)+1.7,z)
  for(let i=0;i<100;i++)frame(p,real,1.7)
  calls=0
  const times=[]
  let max=0
  for(let i=0;i<360;i++){
    p.x=x+Math.sin(i*Math.PI/60)*6
    const start=performance.now(),initial=calls
    frame(p,real,1.7)
    times.push(performance.now()-start)
    max=Math.max(max,calls-initial)
  }
  times.sort((a,b)=>a-b)
  const blades=scene.children[0]
  if(mode!=='legacy'){
    assert(max<=96)
    for(let i=0;i<blades.count;i++){
      blades.getMatrixAt(i,matrix)
      const [x,y,z]=matrix.elements.slice(12,15)
      const hit=surface(x,z,80)
      assert(growsGrass(hit.material)&&Math.abs(y-hit.height)<.001)
    }
  }
  const tris=scene.children.reduce((sum,o)=>sum+o.count*(o.geometry.index?.count??o.geometry.drawRange.count)/3,0)
  rows.push({x,z,mode,calls,max,meanMs:+(times.reduce((a,b)=>a+b)/times.length).toFixed(4),
    p95Ms:+times[342].toFixed(4),tufts:blades.count,tris})
}
for(const [x,z] of [[-766,-140],[-217,45],[421,-95]]){
  for(const mode of ['legacy','on','low'])run(x,z,mode)
}
assert(rows.some(r=>r.mode==='on'&&r.tufts>0))
console.table(rows)
