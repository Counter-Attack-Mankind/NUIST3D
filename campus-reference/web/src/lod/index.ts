import * as T from 'three'
import {isPaving} from '../lighting/surfaces'
import {grove,MIRROR} from './grove'
import {distantTrim} from './horizon'
import {visibility} from './visibility'
import {levels,plant,ready} from './geometry'

const query=new URLSearchParams(location.search)
function option(key:string,def:number,min:number,max:number){
  const x=Number(query.get(key))
  return Number.isFinite(x)&&x>=min&&x<=max?x:def
}
export const cellSize=option('cell',120,30,240)
const close=option('lodNear',35,10,80)
const middle=option('lodFar',120,close+10,500)

type Batch={plant:boolean,mesh:T.InstancedMesh,box:T.Box3,model:T.BufferGeometry[],limit:number,size:number,tier:number}
export async function createLod(root:T.Object3D,buckets:Map<string,T.Mesh[]>,geometryName:Map<T.BufferGeometry,string>,onBatch?:(o:T.Mesh,mesh:T.InstancedMesh,i:number)=>void){
  await ready
  const cache=new Map<T.BufferGeometry,T.BufferGeometry[]>()
  const batches:Batch[]=[]
  for(const group of buckets.values()){
    const first=group[0],mat=first.material as T.Material
    const label=first.userData.name||first.parent?.userData.name||first.name
    const tree=plant.test(mat.name)
    const facade=geometryName.get(first.geometry)?.startsWith('共享立面')
    const trim=facade&&/ · (grout|chalk|midnight|walnut)$/.test(mat.name)
    const limit=/^(W6|V9|D10|R11)\.F/.test(label)?0:/^(W6|V9|D10|R11)\.M/.test(label)||trim?1:2
    if(!tree&&limit===2&&group.length<2&&!label.includes('B cycle-'))continue
    // Keep original GLB geometries and transforms for World, including singleton batches.
    const geo=first.geometry
    const mesh=new T.InstancedMesh(geo,mat,group.length)
    mesh.name=label
    mesh.castShadow=first.castShadow
    mesh.receiveShadow=true
    group.forEach((o,i)=>{mesh.setMatrixAt(i,o.matrixWorld);onBatch?.(o,mesh,i);o.removeFromParent()})
    root.add(mesh)
    if(!tree&&limit===2)continue
    mesh.computeBoundingBox()
    mesh.computeBoundingSphere()
    let model=cache.get(geo)
    if(!model){
      model=tree?levels(geo,mat.name):[geo,geo,geo]
      cache.set(geo,model)
    }
    const size=tree?T.MathUtils.clamp(mesh.boundingBox!.getSize(new T.Vector3()).y/9,.6,1.45):1
    batches.push({plant:tree,mesh,model,limit,size,box:mesh.boundingBox!,tier:-1})
  }
  // Instancing leaves thousands of empty glTF groups. Only prune the render
  // hierarchy after World has copied transforms and material references.
  const prune=(group:T.Object3D)=>{
    for(let i=group.children.length-1;i>=0;i--){
      const c=group.children[i]
      prune(c)
      if(c.children.length===0 && !(c instanceof T.Mesh))group.remove(c)
    }
  }
  prune(root)
  root.updateMatrixWorld(true)
  // Fog attenuates apparent detail. Skip distant subpixel primitives,
  // preserving large silhouettes, ground, bridges and source collision meshes.
  const far:{mesh:T.Mesh,center:T.Vector3,max:number,radius:number}[]=[]
  const managed=new Set<T.Mesh>(batches.map(b=>b.mesh))
  root.traverse(o=>{
    if(!(o instanceof T.Mesh)||managed.has(o)||o.children.length)return
    if(!o.geometry.boundingSphere)o.geometry.computeBoundingSphere()
    if(o instanceof T.InstancedMesh)(o as T.InstancedMesh).computeBoundingSphere()
    const sphere=((o as T.InstancedMesh).boundingSphere||o.geometry.boundingSphere!).clone().applyMatrix4(o.matrixWorld)
    if(sphere.radius<140)far.push({mesh:o,center:sphere.center,radius:sphere.radius,max:o.material.transparent?Infinity:Math.min(1530,305+64*sphere.radius)})
  })
  const reflected:{mesh:T.Mesh,box:T.Box3,max:number,paved:boolean}[]=[]
  const vegetation=batches.filter(b=>b.plant)
  const originals=new Set<T.Mesh>(vegetation.map(b=>b.mesh))
  root.traverse(o=>{
    if(!(o instanceof T.Mesh)||originals.has(o)||o.children.length)return
    const src=o instanceof T.InstancedMesh?o:o.geometry
    if(!src.boundingBox)src.computeBoundingBox()
    const box=src.boundingBox!.clone().applyMatrix4(o.matrixWorld)
    if(box.isEmpty())return
    // Conservative for both the main and shadow passes. The stock sphere
    // around a road or a wall can span several entire campus blocks.
    o.intersectsFrustum=f=>f.intersectsBox(box)
    if(o.material.transparent||o.name.startsWith('河床'))return
    const span=box.getSize(new T.Vector3()).length()
    if(span>1.3)reflected.push({mesh:o,box,paved:isPaving(o.material.name),max:Math.min(316,28+span*4.4)})
  })
  const vis=visibility(root)
  const updateTrim=distantTrim(root)
  const compact=query.get('grove')!=='off'&&query.get('lod')!=='off'
  const plants=compact?grove(root,vegetation,close,middle):undefined
  if(!plants)for(const b of vegetation)b.mesh.layers.enable(MIRROR)
  root.updateMatrixWorld(true)
  root.traverse(o=>{o.matrixAutoUpdate=false;o.matrixWorldAutoUpdate=false})
  function prepare(camera:T.PerspectiveCamera,water?:number,foliage=1,street=false){
    if(water!==undefined){
      for(const {mesh,box,max,paved} of reflected){
        // Do not feed a two-sided receiver back into its own reflected view.
        if(street&&(paved||box.max.y<=water+.045)){
          mesh.layers.disable(MIRROR)
          continue
        }
        if(mesh.visible&&box.distanceToPoint(camera.position)<(street?Math.min(max,98):max))mesh.layers.enable(MIRROR)
        else mesh.layers.disable(MIRROR)
      }
    }
    plants?.(camera,lastScale,water,foliage)
  }
  const prev=new T.Vector3(Infinity,0,0)
  let lastScale=0,lastRange=0
  const off=query.get('lod')==='off'
  const stats={culled:0,tiers:[0,0,0],switches:0,hidden:0,cellSize,close,middle,models:cache.size}
  function update(camera:T.PerspectiveCamera,quality:number,fog=0){
    const p=camera.position
    const scale=quality*Math.tan(75*Math.PI/360)/Math.tan(camera.fov*Math.PI/360)
    // FogExp2 leaves under 1% of contrast beyond this distance.
    const fogRange=fog?Math.max(98,Math.ceil(2.15/fog/12)*12):Infinity
    if(prev.distanceToSquared(p)<.25&&lastScale===scale&&lastRange===fogRange)return false
    lastRange=fogRange
    prev.copy(p);lastScale=scale
    stats.tiers.fill(0);stats.hidden=0
    let dirty=false
    stats.culled=0
    updateTrim(p,scale,off)
    for(const b of far){
      const cutoff=Math.min(fogRange+b.radius,b.max*Math.sqrt(scale))*(b.mesh.visible?1.06:1)
      b.mesh.visible=off||p.distanceToSquared(b.center)<cutoff*cutoff
      if(!b.mesh.visible)stats.culled++
    }
    for(const b of batches){
      const d=b.box.distanceToPoint(p)/(scale*b.size)
      const near=close*(b.tier===0?1.10:1),far=middle*(b.tier<=1&&b.tier>=0?1.1:1)
      const tier=off?0:d<near?0:d<far?1:2
      if(b.tier!==tier){
        if(b.tier!==-1)stats.switches++
        b.mesh.geometry=b.model[tier]
        b.tier=tier
        if(d<85)dirty=true
      }
      const range=Math.min(fogRange,1400*Math.sqrt(scale))*(b.mesh.visible?1.05:1)
      b.mesh.visible=tier<=b.limit&&(off||b.box.distanceToPoint(p)<range)
      stats.tiers[tier]++
      if(!b.mesh.visible)stats.hidden++
    }
    return dirty
  }
  return {stats,update,prepare,visibility:vis}
}
