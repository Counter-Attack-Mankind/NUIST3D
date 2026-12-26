import {northRoad} from './north-road'
import {isLawn} from './grass'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {World} from './world'
import grassNormal from './leafy_grass.jpg'
import pebbles from './pebbles.jpg'
import {basin} from './basin'
import {inlandWater} from './water'

export async function campus(progress:(n:number)=>void){
  const base=import.meta.env.VITE_ASSET_BASE || import.meta.env.BASE_URL
  const url=(ext:string)=>base+'campus.'+ext+'?v='+(import.meta.env.VITE_ASSET_VERSION||'local')
  const get=async(ext:string)=>{
    const r=await fetch(url(ext))
    if(!r.ok)throw Error(r.statusText)
    return r
  }
  const [g,data,grid]=await Promise.all([
    new GLTFLoader().loadAsync(url('glb'),e=>progress(e.total?e.loaded/e.total:0)),
    get('json').then(r=>r.json()),get('bin').then(r=>r.arrayBuffer())
  ])
  if(data.version!==2)throw Error('校园索引版本过旧，请重新导出')
  if(globalThis.crypto?.subtle){
    const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',grid))
    if(Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('')!==data.boundsHash)
      throw Error('碰撞边界与索引不匹配')
  }
  const root=g.scene
  root.updateMatrixWorld(true)
  const nodes=await g.parser.getDependencies('node')

  const buckets=new Map<string,T.Mesh[]>()
  const season=new URLSearchParams(location.search).get('season')
  // Share the GLB's Poly Haven Leafy Grass albedo across all lawns.
  const materials:T.MeshStandardMaterial[]=await g.parser.getDependencies('material')
  const lawn=materials.find(m=>m.name==='中苑 · 春草')?.map
  const loader=new T.TextureLoader()
  const [normal,stone]=await Promise.all([loader.loadAsync(grassNormal),loader.loadAsync(pebbles)])
  normal.flipY=stone.flipY=false
  stone.colorSpace=T.SRGBColorSpace
  for(const tex of [normal,stone,lawn])if(tex){
    tex.wrapS=tex.wrapT=T.RepeatWrapping
    tex.anisotropy=4
  }
  const beds:T.Mesh[]=[]
  root.traverse(o=>{
    if(!(o instanceof T.Mesh))return
    const m=o.material as T.MeshStandardMaterial
    if(m.name==='Base' && (o.parent?.userData.name==='Ground'||o.userData.name==='Ground')){
      const asphalt=materials.find(mat=>mat.name==='West asphalt')?.map
      if(asphalt)northRoad(m,asphalt)
    }
    if(lawn && isLawn(m.name)){
      m.map=lawn
      m.normalMap=normal
      m.normalScale.set(.38,.38)
      m.roughness=.94
      m.color.setRGB(.49,1.08,.39)
      m.onBeforeCompile=shader=>{
        shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
          #include <map_fragment>
          vec3 broad=texture2D(map,mat2(.19,.12,-.12,.19)*vMapUv).rgb;
          diffuseColor.rgb*=clamp(.65+1.8*broad.g,.74,1.32);
        `)
      }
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
      aged.onBeforeCompile=shader=>{
        shader.uniforms.uPatina={value:stone}
        shader.fragmentShader='uniform sampler2D uPatina;\n'+shader.fragmentShader
          .replace('#include <map_fragment>',`
            #include <map_fragment>
            float wear=texture2D(uPatina,vMapUv*.235).g;
            diffuseColor.rgb*=mix(vec3(.52,.57,.48),vec3(1.08),smoothstep(.012,.22,wear));
          `)
      }
      o.material=aged
    }
    if(m.name==='Water'){
      beds.push(basin(o,stone))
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
    }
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
    const key=[o.geometry.uuid,m.uuid,Math.floor(p.x/120),Math.floor(p.z/120)].join('/')
    if(!buckets.has(key))buckets.set(key,[])
    buckets.get(key)!.push(o)
  })
  const world=new World(data,new Float32Array(grid),nodes,beds)
  root.add(...beds)
  for(const group of buckets.values()){
    if(group.length<2)continue
    const first=group[0]
    const mesh=new T.InstancedMesh(first.geometry,first.material,group.length)
    mesh.castShadow=first.castShadow;mesh.receiveShadow=true
    group.forEach((o,i)=>{mesh.setMatrixAt(i,o.matrixWorld);o.removeFromParent()})
    root.add(mesh)
  }
  return {root,world}
}
