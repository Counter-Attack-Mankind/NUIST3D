import * as T from 'three'
import {MeshoptSimplifier as opt} from 'three/addons/libs/meshopt_simplifier.module.js'

export const ready=opt.ready
const foliage=/leaves|Leaf|needles|blossom|叶片|柳叶/
export const plant=/leaves|Leaf|needles|blossom|叶片|柳叶|柳枝|柳梢|bark|Bark|twig|bamboo_prop/

// Sample connected cards, never isolated triangles. Preserve species, atlas and season.
// Groups are nested across levels. Expansion offsets some of the lost crown coverage.
function cards(g:T.BufferGeometry,index:Uint32Array,positions:Float32Array){
  const parent=Int32Array.from({length:positions.length/3},(_,i)=>i)
  function root(i:number){
    while(i!==parent[i])i=parent[i]=parent[parent[i]]
    return i
  }
  for(let i=0;i<index.length;i+=3){
    const a=root(index[i])
    parent[root(index[i+1])]=a
    parent[root(index[i+2])]=a
  }
  const parts=new Map<number,number[]>()
  for(const i of index){
    const k=root(i)
    if(!parts.has(k))parts.set(k,[])
    parts.get(k)!.push(i)
  }
  if(parts.size<12)return
  return (parts.size>=48?[2,6,12]:[2,6]).map(stride=>{
    const ids:number[]=[],xyz:number[]=[],normals:number[]=[],uv:number[]=[]
    const normal=g.getAttribute('normal'),tex=g.getAttribute('uv')
    let n=0
    for(const part of parts.values()){
      if(n++%stride)continue
      const used=new Map<number,number>()
      const center=new T.Vector3()
      const vertices=new Set(part)
      for(const i of vertices)center.add(new T.Vector3().fromArray(positions,3*i))
      center.multiplyScalar(1/vertices.size)
      for(const i of part){
        if(!used.has(i)){
          used.set(i,xyz.length/3)
          const v=new T.Vector3().fromArray(positions,3*i).sub(center)
          v.multiplyScalar(stride===2?1.19:stride===6?1.55:2.1).add(center)
          xyz.push(v.x,v.y,v.z)
          normals.push(normal.getX(i),normal.getY(i),normal.getZ(i))
          if(tex)uv.push(tex.getX(i),tex.getY(i))
        }
        ids.push(used.get(i)!)
      }
    }
    const out=new T.BufferGeometry()
    out.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
    out.setAttribute('normal',new T.Float32BufferAttribute(normals,3))
    if(tex)out.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    out.setIndex(ids)
    return out
  })
}

export function levels(g:T.BufferGeometry,name:string){
  if(!g.index||g.index.count<150)return [g,g,g]
  const index=new Uint32Array(g.index.array),pos=g.getAttribute('position')
  const xyz=new Float32Array(pos.count*3)
  for(let i=0;i<pos.count;i++)xyz.set([pos.getX(i),pos.getY(i),pos.getZ(i)],3*i)
  const leaves=foliage.test(name)&&cards(g,index,xyz)
  if(leaves)return [g,...leaves]
  return [g,...[.46,.16].map(ratio=>{
    if(!opt.supported)return g
    const target=Math.max(36,3*Math.floor(index.length*ratio/3))
    const [ids]=opt.simplify(index,xyz,3,target,ratio>.2?.025:.085,['Prune','Permissive'])
    if(ids.length<12||ids.length>=index.length)return g
    const out=new T.BufferGeometry()
    for(const [key,a] of Object.entries(g.attributes))out.setAttribute(key,a)
    out.setIndex(new T.BufferAttribute(ids,1))
    return out
  })]
}
