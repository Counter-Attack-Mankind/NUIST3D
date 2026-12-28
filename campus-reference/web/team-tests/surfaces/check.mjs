// Node 24, CPU only. Optional argument is a web/ directory with an existing three install.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import {registerHooks,createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {gunzipSync} from 'node:zlib'
const web=process.argv[2]||new URL('../../',import.meta.url).pathname
const requireWeb=createRequire(process.argv[2]?path.resolve(web,'package.json'):new URL('../../package.json',import.meta.url))
const three=pathToFileURL(requireWeb.resolve('three').replace(/three\.cjs$/,'three.module.js')).href
registerHooks({resolve:(name,ctx,next)=>name==='three'?{url:three,shortCircuit:true}:next(name,ctx)})
const T=await import('three')
const {isolateEntranceGlass,installSurfaces}=await import('../../src/surfaces/index.ts')
const scene=JSON.parse(gunzipSync(fs.readFileSync(new URL('../../../../campus-lite/campus.bin',import.meta.url))))
const doc=JSON.parse(scene.doc)
const make=name=>Object.assign(new T.MeshStandardMaterial(),{name})
const materials=doc.materials.map(({name})=>make(name))
const nodes=doc.nodes.map(({name,mesh})=>{
  if(!/^(WY9-10|交通 · )/.test(name)||mesh===undefined)return
  const root=new T.Group()
  for(const slot of doc.meshes[mesh].primitives)root.add(new T.Mesh(undefined,materials[slot.material]))
  return root
})
assert.deepEqual(isolateEntranceGlass(nodes,doc,'off'),{canopy:0,door:0,white:0})
assert.deepEqual(isolateEntranceGlass(nodes,doc),{canopy:2,door:2,white:2})
assert.deepEqual(isolateEntranceGlass(nodes,doc),{canopy:0,door:0,white:0})
for(const role of ['canopy','door']){
  const find=i=>nodes[i].children.find(o=>o.material.userData.surfaceRole===role).material
  assert.equal(find(9161),find(9164))
  assert.equal(find(9161).emissiveIntensity,0)
}
assert.equal(materials[23].name,'D10 pane')
assert.equal(materials[3].name,'中苑 · chalk')
assert.equal(materials[116].name,'D10 lin slate')
assert.equal(nodes[10396].children[0].material.name,'NUIST_Road_Marking')
const parked=make('ParkedAutoPaneDark')
const untouched=parked.onBeforeCompile
const all=[...materials,parked]
materials[103].metalnessMap=new T.Texture()
materials[103].metalness=1
const oldKey=materials[103].customProgramCacheKey()
materials[103].onBeforeCompile=s=>{
  s.uniforms.eWater={value:new T.Vector3()}
  s.fragmentShader='uniform vec3 eWater;\nvarying vec3 ePosition;\n'+s.fragmentShader
}
materials[103].customProgramCacheKey=()=>oldKey+'-previous'
assert.equal(installSurfaces(all,'off').textureBytes,0)
assert.equal(materials[103].metalness,1)
const start=performance.now()
const result=installSurfaces(all)
const ms=performance.now()-start
assert.equal(materials[103].metalness,0)
assert.equal(installSurfaces(all).textureBytes,0)
assert.equal(result.textureBytes,87380)
assert.match(materials[103].customProgramCacheKey(),/-previous-nuist-finish-1-asphalt/)
for(const mat of [parked,...[23,116,234,49,164,173,5,68,77].map(i=>materials[i])])assert.equal(mat.onBeforeCompile,untouched)
const textures=new Set()
let count=0
for(const [i,mat] of materials.entries()){
  const shader={uniforms:{},vertexShader:T.ShaderLib.standard.vertexShader,fragmentShader:T.ShaderLib.standard.fragmentShader}
  mat.onBeforeCompile(shader)
  if(!shader.uniforms.sfMineral)continue
  count++
  textures.add(shader.uniforms.sfMineral.value)
  assert.equal(shader.fragmentShader.split('uniform sampler2D sfMineral;').length,2)
  assert.equal(shader.fragmentShader.split('texture2D(sfMineral').length,3)
  assert.ok(shader.fragmentShader.indexOf('vec3 sfP=')<shader.fragmentShader.indexOf('#include <lights_physical_fragment>'))
  if(i===103){
    assert.match(shader.fragmentShader,/sfWet=eWater.y;/)
    assert.match(shader.fragmentShader,/sfP=ePosition;/)
  }else{
    assert.match(shader.vertexShader,/sfVertex=instanceMatrix\*sfVertex;/)
    assert.match(shader.fragmentShader,/sfWet=0\.;/)
  }
}
assert.equal(textures.size,1)
assert.equal([...textures][0].image.data.byteLength,65536)
assert.equal(count,result.wall+result.paint+result.stone+result.asphalt)
for(const mode of ['wall','road']){
  const r=installSurfaces([make('NUIST_VTarmac'),make('D10 pearl')],mode)
  assert.equal(r.wall,Number(mode==='wall'))
  assert.equal(r.asphalt,Number(mode==='road'))
}
console.log('CPU only',JSON.stringify({result,count,installMs:ms.toFixed(3)}))
