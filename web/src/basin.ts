import * as T from 'three'

// Estimate a continuous section from the existing shoreline. Metres, not survey data.
export function basin(surface:T.Mesh,stone:T.Texture){
  const g=surface.geometry,pos=g.getAttribute('position')
  const edges=new Map<string,[T.Vector3,T.Vector3]>()
  const top:T.Vector3[][]=[]
  for(let i=0;i<(g.index?.count??pos.count);i+=3){
    const tri=[0,1,2].map(j=>new T.Vector3().fromBufferAttribute(pos,g.index?.getX(i+j)??i+j).applyMatrix4(surface.matrixWorld))
    const [a,b,c]=tri
    if(new T.Triangle(a,b,c).getNormal(new T.Vector3()).y<.01)continue
    top.push(tri)
    for(const [u,v] of [[a,b],[b,c],[c,a]]){
      const id=[u,v].map(p=>p.toArray().join(',')).sort().join('/')
      if(!edges.delete(id))edges.set(id,[u,v])
    }
  }
  const shore=[...edges.values()]
  const vertices:number[]=[],depths:number[]=[],floor:number[]=[],uv:number[]=[]
  const cache=new Map<string,number>()
  function depth(p:T.Vector3){
    const key=p.x+','+p.z
    if(cache.has(key))return cache.get(key)!
    let d2=144
    for(const [a,b] of shore){
      const x=b.x-a.x,z=b.z-a.z,u=p.x-a.x,v=p.z-a.z
      const t=T.MathUtils.clamp((u*x+v*z)/(x*x+z*z||1),0,1)
      d2=Math.min(d2,(u-t*x)**2+(v-t*z)**2)
    }
    const h=.55+2.65*(1-Math.exp(-Math.sqrt(d2)/5))
    cache.set(key,h)
    return h
  }
  function bed(p:T.Vector3,h:number){
    floor.push(p.x,p.y-h,p.z);uv.push(p.x/2.6,p.z/2.6+h*.16)
  }
  function split(a:T.Vector3,b:T.Vector3,c:T.Vector3){
    const ab=a.distanceToSquared(b),bc=b.distanceToSquared(c),ca=c.distanceToSquared(a)
    if(Math.max(ab,bc,ca)>16){
      if(bc>ab&&bc>=ca)[a,b,c]=[b,c,a]
      else if(ca>ab&&ca>bc)[a,b,c]=[c,a,b]
      const mid=a.clone().lerp(b,.5)
      split(a,mid,c);split(mid,b,c)
      return
    }
    for(const p of [a,b,c]){
      const h=depth(p)
      vertices.push(p.x,p.y,p.z);depths.push(h);bed(p,h)
    }
  }
  for(const [a,b,c] of top)split(a,b,c)
  for(const [a,b] of shore){
    bed(a,0);bed(b,0);bed(a,.55)
    bed(a,.55);bed(b,0);bed(b,.55)
  }
  const skin=new T.BufferGeometry()
  skin.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
  skin.setAttribute('waterDepth',new T.Float32BufferAttribute(depths,1))
  skin.computeVertexNormals()
  surface.geometry=skin
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(floor,3))
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  geo.computeVertexNormals()
  const bottom=new T.Mesh(geo,new T.MeshLambertMaterial({map:stone,color:0x87ae94,side:T.DoubleSide}))
  bottom.name='河床 · '+surface.name
  bottom.receiveShadow=true
  return bottom
}
