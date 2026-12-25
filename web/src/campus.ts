import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {World} from './world'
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
  const world=new World(data,new Float32Array(grid),nodes)
  const buckets=new Map<string,T.Mesh[]>()
  root.traverse(o=>{
    if(!(o instanceof T.Mesh))return
    const m=o.material as T.MeshStandardMaterial
    if(m.name==='Water')inlandWater(m)
    if(/leaves|Leaf|needles|blossom|叶片|校标/.test(m.name)){
      m.transparent=false;m.alphaTest=.42;m.side=T.DoubleSide;m.depthWrite=true
      if(m.name.includes('银杏'))m.color.setRGB(1.8,1,.24)
      if(m.name.includes('橙红'))m.color.setRGB(2,.55,.2)
    }
    // Blender object-coordinate textures need UVs for glTF rendering.
    if(m.map && !o.geometry.getAttribute('uv')){
      const pos=o.geometry.getAttribute('position')
      const uv=new Float32Array(pos.count*2)
      const point=new T.Vector3()
      for(let i=0;i<pos.count;i++){
        point.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
        uv[i*2]=point.x/4
        uv[i*2+1]=-point.z/4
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
