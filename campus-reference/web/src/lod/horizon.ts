import * as T from 'three'

// Render-only index for subpixel trims. Never filter paths, the ground, water,
// glass, lights or vehicles. Preserve complete large surfaces, the source bounds
// and all collision buffers. Resolve thickness in world metres after glTF scaling.
export function distantTrim(root:T.Object3D){
  const rows:{mesh:T.Mesh,full:T.BufferGeometry,far:T.BufferGeometry,box:T.Box3}[]=[]
  const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
  if(new URLSearchParams(location.search).get('trim')!=='off')root.traverse(o=>{
    if(!(o instanceof T.Mesh)||o instanceof T.InstancedMesh||o instanceof T.SkinnedMesh||
       o.morphTargetInfluences||o.children.length||o.material.transparent||!o.castShadow)return
    const full=o.geometry as T.BufferGeometry
    if(!full.index||full.index.count<4500||full.groups.length||full.drawRange.start||isFinite(full.drawRange.count))return
    const m=o.material.name as string
    if(!/^(中苑 · (slate|chalk|grout)|052 Frame|D10 (frame|rail|silver|chalk|graphite)|E5 · (暖白|铝框|桥面细石))$/.test(m))return
    const keep:number[]=[],pos=full.attributes.position,ids=full.index.array
    for(let i=0;i<ids.length;i+=3){
      a.fromBufferAttribute(pos,ids[i]).applyMatrix4(o.matrixWorld)
      b.fromBufferAttribute(pos,ids[i+1]).applyMatrix4(o.matrixWorld)
      c.fromBufferAttribute(pos,ids[i+2]).applyMatrix4(o.matrixWorld)
      const span=Math.max(a.distanceToSquared(b),a.distanceToSquared(c),b.distanceToSquared(c))
      if(span<36&&b.sub(a).cross(c.sub(a)).lengthSq()<.11*.11*span)continue
      keep.push(ids[i],ids[i+1],ids[i+2])
    }
    if(keep.length>ids.length*.75) return
    const far=new T.BufferGeometry()
    for(const [k,v] of Object.entries(full.attributes))far.setAttribute(k,v)
    far.setIndex(keep)
    if(!full.boundingBox)full.computeBoundingBox()
    if(!full.boundingSphere)full.computeBoundingSphere()
    far.boundingBox=full.boundingBox
    far.boundingSphere=full.boundingSphere
    rows.push({mesh:o,full,far,box:full.boundingBox!.clone().applyMatrix4(o.matrixWorld)})
  })
  return (p:T.Vector3,scale:number,off:boolean)=>{
    for(const row of rows){
      const threshold=(row.mesh.geometry===row.full?370:320)*Math.max(.86,scale)
      row.mesh.geometry=!off&&row.box.distanceToPoint(p)>threshold?row.far:row.full
    }
  }
}
