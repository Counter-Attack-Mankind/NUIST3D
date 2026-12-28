import * as T from 'three'

// The water and the bed are indexed independently of the archived GLB. Work in
// world metres so that coincident borders between whole water bodies disappear.
type Edge={a:T.Vector3,b:T.Vector3,x:number,z:number,inv:number}
type Face=[T.Vector3,T.Vector3,T.Vector3]
type Body={surface:T.Mesh,faces:Face[]}
const cell=(n:number)=>Math.floor(n/12)
const bin=(x:number,z:number)=>x*65536+z
const id=(v:T.Vector3)=>v.x+','+v.y+','+v.z

export function basins(surfaces:T.Mesh[],stone:T.Texture){
  const edges=new Map<string,Edge>()
  const bodies:Body[]=[]
  const normal=new T.Vector3()
  for(const surface of surfaces){
    const g=surface.geometry,pos=g.getAttribute('position')
    const points=Array.from({length:pos.count},(_,i)=>
      new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(surface.matrixWorld))
    const at=(i:number)=>points[g.index?.getX(i)??i]
    const faces:Face[]=[]
    for(let i=0;i<(g.index?.count??pos.count);i+=3){
      const a=at(i),b=at(i+1),c=at(i+2)
      if(T.Triangle.getNormal(a,b,c,normal).y<.01)continue
      faces.push([a,b,c])
      for(const [p,q] of [[a,b],[b,c],[c,a]]){
        const u=id(p),v=id(q)
        const key=u<v?u+'/'+v:v+'/'+u
        if(edges.delete(key))continue
        const x=q.x-p.x,z=q.z-p.z
        edges.set(key,{a:p,b:q,x,z,inv:1/(x*x+z*z||1)})
      }
    }
    bodies.push({surface,faces})
  }
  // The fitted profile flattens after 12 m. An edge only affects bins within
  // this radius. Projection onto the actual segment is still exact.
  const grid=new Map<number,Edge[]>()
  for(const edge of edges.values()){
    const {a,b}=edge
    for(let x=cell(Math.min(a.x,b.x))-1;x<=cell(Math.max(a.x,b.x))+1;x++)
      for(let z=cell(Math.min(a.z,b.z))-1;z<=cell(Math.max(a.z,b.z))+1;z++){
        const key=bin(x,z)
        if(!grid.has(key))grid.set(key,[])
        grid.get(key)!.push(edge)
      }
  }
  function depth(p:T.Vector3){
    let d2=144
    for(const {a,x,z,inv} of grid.get(bin(cell(p.x),cell(p.z)))??[]){
      if(Math.abs(a.y-p.y)>.02)continue
      const u=p.x-a.x,v=p.z-a.z,t=T.MathUtils.clamp((u*x+v*z)*inv,0,1)
      d2=Math.min(d2,(u-t*x)**2+(v-t*z)**2)
    }
    return .55+2.65*(1-Math.exp(-Math.sqrt(d2)/5))
  }
  const material=new T.MeshLambertMaterial({map:stone,color:0x739581,side:T.DoubleSide})
  return bodies.map(({surface,faces})=>{
    const vertices:number[]=[],depths:number[]=[],floor:number[]=[],uv:number[]=[],indices:number[]=[]
    const local=surface.matrixWorld.clone().invert(),tmp=new T.Vector3()
    const used=new Map<string,number>()
    function bed(p:T.Vector3,h:number){
      floor.push(p.x,p.y-h,p.z)
      uv.push(p.x/2.6,p.z/2.6+h*.16)
    }
    function point(p:T.Vector3){
      const key=id(p),prior=used.get(key)
      if(prior!==undefined)return prior
      const i=depths.length,h=depth(p)
      used.set(key,i)
      tmp.copy(p).applyMatrix4(local)
      vertices.push(tmp.x,tmp.y,tmp.z)
      depths.push(h)
      bed(p,h)
      return i
    }
    function split(a:T.Vector3,b:T.Vector3,c:T.Vector3){
      const ab=a.distanceToSquared(b),bc=b.distanceToSquared(c),ca=c.distanceToSquared(a)
      if(Math.max(ab,bc,ca)<=16){
        indices.push(point(a),point(b),point(c))
        return
      }
      if(bc>ab&&bc>=ca)[a,b,c]=[b,c,a]
      else if(ca>ab&&ca>bc)[a,b,c]=[c,a,b]
      const mid=a.clone().add(b).multiplyScalar(.5)
      split(a,mid,c)
      split(mid,b,c)
    }
    for(const [a,b,c] of faces)split(a,b,c)
    const skin=new T.BufferGeometry()
    skin.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
    skin.setAttribute('waterDepth',new T.Float32BufferAttribute(depths,1))
    skin.setIndex(indices)
    skin.computeVertexNormals()
    surface.geometry=skin
    // Keep the joint between the wall and floor hard, unlike the interior bed.
    for(const {a,b} of edges.values()){
      if(!used.has(id(a))||!used.has(id(b)))continue
      const i=floor.length/3
      bed(a,0);bed(b,0);bed(a,.55);bed(b,.55)
      indices.push(i,i+1,i+2,i+2,i+1,i+3)
    }
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(floor,3))
    geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    geo.setIndex(indices)
    geo.computeVertexNormals()
    const bottom=new T.Mesh(geo,material)
    bottom.name='河床 · '+surface.name
    bottom.receiveShadow=true
    return bottom
  })
}
