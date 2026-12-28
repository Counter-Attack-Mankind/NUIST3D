import {compactScene} from './explore/compact'
import {cellSize,createLod} from './lod'
import {installPlants} from './vegetation/materials'
import {isLawn} from './grass'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {World} from './world'
import grassNormal from './leafy_grass.jpg'
import pebbles from './pebbles.jpg'
import {basins} from './basin'
import {inlandWater,waterTime} from './water'
import {aerators} from './aerators'
import {Fleet} from './explore/fleet'
import {isolateParkedPanes} from './lighting/parked'
import {frameReturns} from './frame-returns'
import {isolateEntranceGlass,installSurfaces} from './surfaces'
import {localLight} from './explore/light'
import {westLight} from './west-light'

// Material hooks live as long as the scene. Keep their closures outside
// the loader so they cannot retain the GLB parser, binary and object caches.
type Compile=T.MeshStandardMaterial['onBeforeCompile']
const lawnTint:Compile=shader=>{
  shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
    #include <map_fragment>
    vec3 broad=texture2D(map,mat2(.19,.12,-.12,.19)*vMapUv).rgb;
    diffuseColor.rgb*=clamp(.65+1.8*broad.g,.74,1.32);
  `)
}

const patina=(stone:T.Texture):Compile=>shader=>{
  shader.uniforms.uPatina={value:stone}
  shader.fragmentShader='uniform sampler2D uPatina;\n'+shader.fragmentShader
    .replace('#include <map_fragment>',`
      #include <map_fragment>
      float wear=texture2D(uPatina,vMapUv*.235).g;
      diffuseColor.rgb*=mix(vec3(.52,.57,.48),vec3(1.08),smoothstep(.012,.22,wear));
    `)
}

// The full, self-contained GLB has two transient array buffers in Three r188:
// FileLoader's response and GLTFBinaryExtension's copy of the BIN chunk.
// Geometry uses sliced bufferViews or Meshopt output. Only release the two
// owned containers after all E12 dependencies have resolved. Older browsers
// fall back to ordinary garbage collection. Never detach a shared cache entry.
function releaseContainer(value:unknown){
  if(value instanceof ArrayBuffer&&value.byteLength&&!T.Cache.enabled){
    const owned=value as ArrayBuffer & {transfer?:(bytes:number)=>ArrayBuffer}
    owned.transfer?.(0)
  }
}

export async function campus(progress:(n:number)=>void){
  const base=import.meta.env.VITE_ASSET_BASE || import.meta.env.BASE_URL
  async function fullScene(){
  const url=(ext:string)=>base+'campus.'+ext+'?v='+(import.meta.env.VITE_ASSET_VERSION||'local')
  const get=async(ext:string)=>{
    const r=await fetch(url(ext))
    if(!r.ok)throw Error(r.statusText)
    return r
  }
  const [data,grid]=await Promise.all([
    get('json').then(r=>r.json()),get('bin').then(r=>r.arrayBuffer())
  ])
  const packed=MeshoptDecoder.supported && data.meshoptBytes>0 && !new URLSearchParams(location.search).has('raw')
  const load=async(ext:string)=>{
    const file=url(ext)
    const bytes=await new T.FileLoader().setResponseType('arraybuffer')
      .loadAsync(file,e=>progress(e.total?e.loaded/e.total:0))
    try{
      return await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
        .parseAsync(bytes,T.LoaderUtils.extractUrlBase(file))
    }finally{releaseContainer(bytes)}
  }
  const g=packed?await load('meshopt.glb').catch(()=>load('glb')):await load('glb')
  return {data,grid,g}
  }
  const lite=import.meta.env.VITE_LITE==='1'||(import.meta.env.DEV&&new URLSearchParams(location.search).has('lite'))
  const {data,grid,g}=lite?await compactScene(base,progress):await fullScene()
  if(data.version!==2)throw Error('校园索引版本过旧，请重新导出')
  if(globalThis.crypto?.subtle){
    const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',grid))
    if(Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('')!==data.boundsHash)
      throw Error('碰撞边界与索引不匹配')
  }
  const root=g.scene
  root.updateMatrixWorld(true)
  const nodes=await g.parser.getDependencies('node')
  // Separate the glass before instancing or installing the room lighting hooks.
  const panes=isolateParkedPanes(nodes,g.parser.json)
  const entries=isolateEntranceGlass(nodes,g.parser.json)
  if(import.meta.env.DEV)console.info('Parked glass',JSON.stringify(panes))

  const geometryName=new Map<T.BufferGeometry,string>()
  const buckets=new Map<string,T.Mesh[]>()
  const season=new URLSearchParams(location.search).get('season')
  // Share the GLB's Poly Haven Leafy Grass albedo across all lawns.
  const materials:T.MeshStandardMaterial[]=await g.parser.getDependencies('material')
  const frames=frameReturns(root,nodes,g.parser.json,materials)
  if(import.meta.env.DEV)console.info('Close returns',frames)
  const lawn=materials.find(m=>m.name==='中苑 · 春草')?.map
  const loader=new T.TextureLoader()
  const [normal,stone]=await Promise.all([loader.loadAsync(grassNormal),loader.loadAsync(pebbles)])
  normal.flipY=stone.flipY=false
  stone.colorSpace=T.SRGBColorSpace
  for(const tex of [normal,stone,lawn])if(tex){
    tex.wrapS=tex.wrapT=T.RepeatWrapping
    tex.anisotropy=4
  }
  const water:T.Mesh[]=[]
  root.traverse(o=>{
    if(!(o instanceof T.Mesh))return
    const m=o.material as T.MeshStandardMaterial
    if(m.name.startsWith('D10 · 铜色叶篱')){m.color.setRGB(2.65,.103,.395);m.emissive.setRGB(.242,.014,.058)}
    if(m.name.startsWith('NUIST_') || m.name.startsWith('D10 ')){
      for(const tex of [m.map,m.normalMap,m.roughnessMap,m.aoMap])if(tex)tex.anisotropy=4
      if(m.name.startsWith('NUIST_Glass'))m.envMapIntensity=2.5
    }
    if(lawn && isLawn(m.name)){
      m.map=lawn
      m.normalMap=normal
      m.normalScale.set(.38,.38)
      m.roughness=.94
      m.color.setRGB(.49,1.08,.39)
      m.onBeforeCompile=lawnTint
    }
    if(m.name==='E5 · 毛石护坡'){
      m.map=stone
      m.color.setRGB(.76,.79,.8)
    }
    if(m.name==='E5 · 桥面细石' && /聚贤桥/.test(o.name+(o.parent?.name||''))){
      // Modulate the original granite with low-frequency weathering and joint stains.
      const aged=m.clone()
      aged.color.setRGB(.86,.86,.79)
      aged.roughness=.91
      aged.onBeforeCompile=patina(stone)
      o.material=aged
    }
    if(m.name==='Water'){
      water.push(o)
      inlandWater(m)
      o.castShadow=false
      return
    }
    if(/leaves|Leaf|needles|blossom|叶片|校标/.test(m.name)){
      m.transparent=false;m.alphaTest=.42;m.side=T.DoubleSide;m.depthWrite=true
      // Keep source autumn and blossom textures available as separate previews.
      if(m.name.startsWith('ginkgo_leaves') && season!=='autumn')m.color.setRGB(.21,.67,.46)
      if(season==='autumn' && m.name.startsWith('plane_leaves'))m.color.setRGB(1.94,.73,.26)
      if(season==='autumn' && m.name.startsWith('beech_leaves'))m.color.setRGB(2.28,.36,.16)
      if(m.name.includes('橙红') && season==='autumn')m.color.setRGB(2,.55,.2)
      if(m.name.includes('blossom') && season!=='spring')m.color.setRGB(.09,.32,.058)
      if(m.name.startsWith('V9 plum leaves'))m.color.setRGB(1.27,.103,.611)
    }
    if(m.name.startsWith('V fan leaf'))m.side=T.DoubleSide
    // Blender object-coordinate textures need UVs for glTF rendering.
    if(m.map && !o.geometry.getAttribute('uv')){
      const pos=o.geometry.getAttribute('position')
      const uv=new Float32Array(pos.count*2)
      const point=new T.Vector3()
      for(let i=0;i<pos.count;i++){
        point.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
        uv[i*2]=point.x/4
        uv[i*2+1]=m.map===stone ? point.y/2.5 : -point.z/4
        if(m.map===stone)uv[i*2]=(point.x+point.z)/2.5
      }
      o.geometry.setAttribute('uv',new T.BufferAttribute(uv,2))
      for(const map of [m.map,m.roughnessMap])if(map){
        map.wrapS=map.wrapT=T.RepeatWrapping
        map.anisotropy=4
      }
    }
    // Approximate the source's muted paving after Blender's HSV nodes are flattened.
    if(m.name==='West asphalt')m.color.setRGB(.86,1,1.19)
    if(m.name==='West pavement')m.color.setRGB(1.08,1.24,1.42)
    if(/^(LIB-SOUTH|West asphalt|West pavement|中苑 · 春草)/.test(m.name)){
      for(const map of [m.map,m.normalMap,m.roughnessMap])if(map)map.anisotropy=4
    }
    o.receiveShadow=true
    o.castShadow=!m.transparent
    const p=new T.Vector3().setFromMatrixPosition(o.matrixWorld)
    const id=g.parser.associations.get(o)?.meshes
    if(id!==undefined)geometryName.set(o.geometry,g.parser.json.meshes[id].name||'')
    const key=[o.geometry.uuid,m.uuid,Math.floor(p.x/cellSize),Math.floor(p.z/cellSize)].join('/')
    if(!buckets.has(key))buckets.set(key,[])
    buckets.get(key)!.push(o)
  })
  // GLTFLoader derives material variants for normal orientation and vertex attributes.
  // Apply lighting to the final materials actually attached to drawables.
  const active=new Set<T.MeshStandardMaterial>()
  root.traverse(o=>{
    if(o instanceof T.Mesh&&o.material.isMeshStandardMaterial)active.add(o.material)
  })
  await westLight(Array.from(active))
  localLight(active)
  const surfaces=installSurfaces(active)
  if(import.meta.env.DEV)console.info('Surface finish',JSON.stringify({entries,surfaces}))
  const beds=basins(water,stone)
  const world=new World(data,new Float32Array(grid),nodes,beds)
  root.add(...beds)
  const fleet=new Fleet(nodes,world)
  const lod=await createLod(root,buckets,geometryName,fleet.batch)
  // Install the actual plant programs before compiling the main and reflected views.
  const plants=new URLSearchParams(location.search)
  if(plants.get('vegetation')!=='off')installPlants(root,plants)
  if(nodes.some((o:T.Object3D)=>o.userData.name==='R11 · 临江楼 · 湖面两处喷泉浮体'))root.add(aerators(waterTime))
  if(!lite&&!g.parser.json.buffers[0].uri){
    releaseContainer(await g.parser.getDependency('buffer',0))
  }
  return {root,world,lod,fleet,source:String(data.source)}
}
