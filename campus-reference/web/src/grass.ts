import * as T from 'three'
import type {World} from './world'

export const isLawn=(name:string)=>/^(中苑 · 春草|E5 · 地被|Grass|052 Grass52)$/.test(name)

// Near-field blades exist only on ray-confirmed lawn cells. Cache across flight frames.
export function grass(scene:T.Scene){
  let seed=177
  function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const verts:number[]=[],colors:number[]=[]
  for(let i=0;i<155;i++){
    const x=(rand()-.5)*.49,z=(rand()-.5)*.49,h=.038+rand()*.065
    const a=rand()*6.283,dx=Math.cos(a)*.004,dz=Math.sin(a)*.004
    verts.push(x-dx,-.01,z-dz,x+dx,-.01,z+dz,x+dz*8,h,z-dx*8)
    const v=.6+rand()*.55
    colors.push(.038,.075,.012,.045,.09,.018,.26*v,.42*v,.066*v)
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(verts,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  geo.computeVertexNormals()
  const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
  // Nested blade sets use the same roots at every viewing distance. Fade
  // additional blades in by height, leaving the outer set in place.
  const patches=[[0,39,24],[39,84,17],[84,155,11]].map(([a,b,r])=>{
    const g=geo.clone()
    g.setDrawRange(a*3,(b-a)*3)
    const patch=new T.InstancedMesh(g,mat,(r*2+1)**2)
    patch.frustumCulled=false
    patch.receiveShadow=true
    patch.count=0
    scene.add(patch)
    return {patch,r}
  })
  type Ground={h:number,hx:number,hz:number}|null
  let cache=new Map<number,Ground>(),prevX=Infinity,prevZ=Infinity,complete=false
  const matrix=new T.Matrix4(),normal=new T.Vector3()
  const offsets:{x:number,z:number,d:number}[]=[]
  for(let x=-24;x<=24;x++)for(let z=-24;z<=24;z++){
    const d=Math.hypot(x,z)
    if(d<24)offsets.push({x,z,d})
  }
  offsets.sort((a,b)=>a.d-b.d)
  return (p:T.Vector3,world:World,agl:number)=>{
    const visible=agl<14&&p.y>=world.water(p.x,p.z)
    for(const {patch} of patches)patch.visible=visible
    if(!visible)return
    const cx=Math.round(p.x*2),cz=Math.round(p.z*2)
    if(complete&&prevX===cx&&prevZ===cz)return
    prevX=cx;prevZ=cz;complete=true
    const next=new Map<number,Ground>()
    let checks=0
    for(const {patch} of patches)patch.count=0
    for(const {x,z,d} of offsets){
      const u=cx+x,v=cz+z,key=u*65536+v
      let cell=cache.get(key)
      if(cell===undefined){
        if(checks++>=150){complete=false;continue}
        const s=world.surface(u/2,v/2,80,false,normal)
        const lawn=isLawn(s.material)||s.material==='NUIST_Grass'
        cell=lawn&&Math.abs(normal.y)>.65?
          {h:s.height,hx:-normal.x/normal.y,hz:-normal.z/normal.y}:null
      }
      next.set(key,cell)
      if(!cell)continue
      const {h,hx,hz}=cell
      const scale=.95+.16*Math.sin(u*7+v*3)
      matrix.makeRotationY((u*45+v*13)*Math.PI/2)
      // Shear the roots to follow the ramp but keep the tips growing up.
      const e=matrix.elements
      e[1]=hx*e[0]+hz*e[2]
      e[9]=hx*e[8]+hz*e[10]
      matrix.setPosition(u/2,h,v/2)
      for(const {patch,r} of patches){
        if(d>=r)break
        e[5]=Math.min(1,(r-d)*.24)*scale
        patch.setMatrixAt(patch.count++,matrix)
      }
    }
    for(const {patch} of patches)if(patch.count)patch.instanceMatrix.needsUpdate=true
    cache=next
  }
}
