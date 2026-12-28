import * as T from 'three'
import type {World} from '../world'

export const isLawn=(name:string)=>/^(中苑 · 春草|E5 · 地被|Grass|052 Grass52)$/.test(name)
// NUIST_Grass already has its own PBR set. Do not opt it into campus.ts's UV fallback.
export const growsGrass=(name:string)=>isLawn(name)||name==='NUIST_Grass'

function random(x:number,z:number,salt:number){
  let n=Math.imul(x,0x9e3779b1)^Math.imul(z,0x85ebca77)^salt
  n=Math.imul(n^(n>>>16),0x7feb352d)
  n=Math.imul(n^(n>>>15),0x846ca68b)
  return ((n^(n>>>16))>>>0)/4294967296
}

// Three small fans with tapered, bending blades. No alpha blending or depth cards.
function tuft(){
  const points:number[]=[],colors:number[]=[],indices:number[]=[]
  for(let i=0;i<12;i++){
    const a=i*2.39996,dx=Math.cos(a),dz=Math.sin(a)
    const x=.094*Math.cos(i%3*2.094)+dx*.026,z=.094*Math.sin(i%3*2.094)+dz*.026
    const w=.003+random(i,1,2)*.002,h=.047+random(i,1,3)*.052
    const bend=.018+random(i,1,4)*.034,v=.68+random(i,1,5)*.44
    const k=points.length/3
    for(const [t,side] of [[0,-1],[0,1],[.57,-.68],[.57,.68],[1,0]]){
      points.push(x+dx*t*t*bend-dz*w*side,t*h-.004,z+dz*t*t*bend+dx*w*side)
      colors.push((.044+.15*t)*v,(.065+.209*t)*v,(.014+.039*t)*v)
    }
    indices.push(k,k+1,k+2,k+1,k+3,k+2,k+2,k+3,k+4)
  }
  const geo=new T.BufferGeometry()
  geo.setIndex(indices)
  geo.setAttribute('position',new T.Float32BufferAttribute(points,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  geo.computeVertexNormals()
  return geo
}

type Cell={u:number,v:number,x:number,z:number,h:number,dx:number,dz:number,valid:boolean,matrix:T.Matrix4}
const slot=(u:number,v:number)=>(u&63)*64+(v&63)
const margin=(c:Cell,n:Cell|undefined,u:number,v:number)=>n?.valid&&n.u===u&&n.v===v&&
  Math.abs(n.h-c.h-c.dx*(n.x-c.x)-c.dz*(n.z-c.z))<.065

export function nearGrass(scene:T.Scene,low:boolean){
  const radius=low?9:12
  const offsets:{x:number,z:number,d:number}[]=[]
  const r=radius*2+3
  for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++){
    const d=x*x+z*z
    if(d<=r*r)offsets.push({x,z,d})
  }
  offsets.sort((a,b)=>a.d-b.d)
  const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
  mat.customProgramCacheKey=()=>'tuft-'+radius
  mat.onBeforeCompile=shader=>{
    shader.uniforms.tuftRange={value:radius}
    shader.vertexShader='uniform float tuftRange;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      float tuftDistance=distance(instanceMatrix[3].xyz,cameraPosition);
      float tuftFade=1.-smoothstep(6.,tuftRange,tuftDistance);
      transformed.y=mix(-.004,transformed.y,tuftFade);
    `)
  }
  const mesh=new T.InstancedMesh(tuft(),mat,offsets.length)
  mesh.name='近草 · 固定地表采样'
  mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
  mesh.receiveShadow=true
  mesh.count=0
  mesh.visible=false
  mesh.boundingSphere=new T.Sphere()
  scene.add(mesh)
  const stats={queries:0,totalQueries:0,instances:0,capacity:offsets.length,complete:false}
  mesh.userData.grass=stats
  const cells:Array<Cell|undefined>=new Array(4096)
  const normal=new T.Vector3()
  let cx=Infinity,cz=Infinity,owner:World|undefined
  function sample(u:number,v:number,world:World){
    const index=slot(u,v)
    let c=cells[index]
    if(!c)c=cells[index]={u,v,x:0,z:0,h:0,dx:0,dz:0,valid:false,matrix:new T.Matrix4()}
    c.u=u;c.v=v
    c.x=u*.5+(random(u,v,1)-.5)*.31
    c.z=v*.5+(random(u,v,2)-.5)*.31
    const hit=world.surface(c.x,c.z,80,false,normal)
    c.h=hit.height
    // E12 roof planters reuse NUIST_Grass above 7.7 m. Ground lawns peak near 2.1 m.
    c.valid=growsGrass(hit.material)&&Number.isFinite(c.h)&&c.h<4&&Math.abs(normal.y)>.72
    if(!c.valid)return
    c.dx=-normal.x/normal.y;c.dz=-normal.z/normal.y
    c.matrix.makeRotationY(random(u,v,3)*Math.PI*2)
    const e=c.matrix.elements
    e[1]=c.dx*e[0]+c.dz*e[2]
    e[9]=c.dx*e[8]+c.dz*e[10]
    e[5]=.65+.45*random(u,v,4)
    c.matrix.setPosition(c.x,c.h,c.z)
  }
  return (p:T.Vector3,world:World,agl:number)=>{
    stats.queries=0
    mesh.visible=false
    if(!(agl<radius)||p.y<world.water(p.x,p.z))return
    const x=Math.round(p.x*2),z=Math.round(p.z*2)
    if(owner!==world){
      owner=world
      cells.fill(undefined)
      stats.complete=false
    }
    if(stats.complete&&cx===x&&cz===z){mesh.visible=mesh.count>0;return}
    cx=x;cz=z
    stats.complete=true
    const deadline=performance.now()+.7
    for(const offset of offsets){
      const u=x+offset.x,v=z+offset.z,c=cells[slot(u,v)]
      if(c?.u===u&&c.v===v)continue
      // Check in small groups. A cold BVH construction may exceed the soft deadline.
      if(stats.queries>=96||(stats.queries%8===0&&stats.queries>0&&performance.now()>=deadline)){
        stats.complete=false
        break
      }
      sample(u,v,world)
      stats.queries++
    }
    stats.totalQueries+=stats.queries
    mesh.count=0
    let lo=Infinity,hi=-Infinity
    for(const offset of offsets){
      if(offset.d>(r-1)**2)break
      const u=x+offset.x,v=z+offset.z,c=cells[slot(u,v)]
      if(!c?.valid||c.u!==u||c.v!==v)continue
      // Leave one sample of clearance to paths, water, steps and discontinuities.
      if(!margin(c,cells[slot(u-1,v)],u-1,v)||!margin(c,cells[slot(u+1,v)],u+1,v)||
         !margin(c,cells[slot(u,v-1)],u,v-1)||!margin(c,cells[slot(u,v+1)],u,v+1))continue
      if(low&&random(u,v,5)<.42)continue
      lo=Math.min(lo,c.h);hi=Math.max(hi,c.h)
      mesh.setMatrixAt(mesh.count++,c.matrix)
    }
    stats.instances=mesh.count
    if(!mesh.count)return
    const bounds=mesh.boundingSphere!
    bounds.center.set(x*.5,(lo+hi)/2,z*.5)
    bounds.radius=Math.hypot(radius+1.5,(hi-lo)/2+.35)
    mesh.instanceMatrix.clearUpdateRanges()
    mesh.instanceMatrix.addUpdateRange(0,mesh.count*16)
    mesh.instanceMatrix.needsUpdate=true
    mesh.visible=true
  }
}
