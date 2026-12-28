import * as T from 'three'
import type {World} from '../world'
import {MIRROR} from '../lod/grove'
type Vehicle={
  label:string,model:number,p:T.Vector3,home:T.Matrix4,yaw:number,
  remove:(()=>void)[],body?:T.Group,wheels?:T.Group[],crank?:T.Group
}
const up=new T.Vector3(0,1,0)
const hidden=new T.Matrix4().makeTranslation(0,-9000,0)
const point=new T.Vector3()
export type Ride='bike'|'scooter'
type Template={mesh:T.Mesh,tier:string}[]

// Split the original three LOD meshes into rigid and spinning parts once per model.
// The front wheel is +X in parked.py. The in-game forward direction is -Z.
function create(model:number,parts:Template){
  const body=new T.Group(),chassis=new T.Group(),crank=new T.Group(),wheels=[new T.Group(),new T.Group()]
  const radius=model?.239:.339,offset=model?.548:.534
  body.add(chassis)
  chassis.rotation.y=Math.PI/2
  crank.position.set(-.06,.321,0)
  wheels.forEach((o,i)=>o.position.set(i?offset:-offset,radius,0))
  chassis.add(...wheels,crank)
  for(const {mesh,tier} of parts){
    const geo=mesh.geometry,idx=geo.index!
    const name=(mesh.material as T.Material).name
    const batches=[[],[],[],[]] as number[][]
    const pos=geo.getAttribute('position')
    const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
    for(let i=0;i<idx.count;i+=3){
      const ids=[idx.getX(i),idx.getX(i+1),idx.getX(i+2)]
      a.fromBufferAttribute(pos,ids[0]);b.fromBufferAttribute(pos,ids[1]);c.fromBufferAttribute(pos,ids[2])
      const p=point.copy(a).add(b).add(c).multiplyScalar(1/3)
      const cx=p.x>0?offset:-offset
      let group=0
      if((tier==='B'&&name==='V rubber' || tier==='F'&&/V (rim|slate)/.test(name) ||
        tier==='M'&&/V (rim|saddle)/.test(name))&&
        [a,b,c].every(v=>Math.hypot(v.x-cx,v.y-radius)<radius+.007&&Math.abs(v.z)<.092))group=cx>0?2:1
      if(!model&&name==='V saddle'&&tier==='M'&&Math.abs(p.x+.06)<.217&&
        Math.abs(p.y-.32)<.03&&Math.abs(p.z)>.018&&Math.abs(p.z)<.192&&!(p.x<-.27&&Math.abs(p.z)<.105))group=3
      if(model&&tier==='M'&&name==='V saddle'&&p.y<.25&&p.x<-.24&&p.x>-.49)continue
      batches[group].push(...ids)
    }
    for(const [i,ids] of batches.entries()){
      if(!ids.length)continue
      const target=[chassis,...wheels,crank][i]
      const geometry=new T.BufferGeometry()
      for(const [key,attr]of Object.entries(geo.attributes))geometry.setAttribute(key,attr)
      geometry.setIndex(ids)
      const m=new T.Mesh(geometry,mesh.material)
      m.castShadow=true;m.receiveShadow=true
      m.layers.enable(MIRROR)
      m.position.copy(target.position).negate()
      target.add(m)
    }
  }
  return {body,wheels,crank}
}

export class Fleet{
  vehicles:Vehicle[]=[]
  private templates=new Map<number,Template>()
  private groups=new Map<number,ReturnType<typeof create>>()
  private lookup=new WeakMap<T.Mesh,Vehicle>()
  active?:Vehicle
  phase=0
  constructor(nodes:T.Object3D[],private world:World){
    const centers=new Map<string,Vehicle>()
    const cycles=nodes.filter(o=>/([BMF]) cycle-[0-3]/.test(o.userData.name??''))
    const key=(o:T.Object3D)=>new T.Vector3().setFromMatrixPosition(o.matrixWorld).toArray().map(n=>n.toFixed(3)).join(',')
    for(const o of cycles){
      const label=String(o.userData.name)
      const match=label.match(/B cycle-([0-3])/)
      if(!match)continue
      const p=new T.Vector3().setFromMatrixPosition(o.matrixWorld)
      const forward=new T.Vector3(1,0,0).transformDirection(o.matrixWorld)
      const yaw=Math.atan2(-forward.x,-forward.z)
      const item={label,p,home:o.matrixWorld.clone().invert(),yaw,model:+match[1],remove:[]}
      this.vehicles.push(item);centers.set(key(o),item)
    }
    const seen=new Set<string>()
    for(const o of cycles){
      const item=centers.get(key(o))
      if(!item)continue
      const tier=String(o.userData.name).match(/([BMF]) cycle-/)![1]
      const id=item.model+tier
      const template=this.templates.get(item.model)??[]
      o.traverse(m=>{
        if(!(m instanceof T.Mesh))return
        this.lookup.set(m,item)
        if(!seen.has(id))template.push({mesh:m,tier})
      })
      this.templates.set(item.model,template)
      seen.add(id)
    }
  }
  batch=(source:T.Mesh,mesh:T.InstancedMesh,i:number)=>{
    const bike=this.lookup.get(source)
    if(!bike)return
    bike.remove.push(()=>{mesh.setMatrixAt(i,hidden);mesh.instanceMatrix.needsUpdate=true})
  }
  closest(p:T.Vector3,kind?:Ride,max=3.55){
    let result:Vehicle|undefined
    let best=max*max
    for(const bike of this.vehicles){
      if(bike===this.active||Math.abs(p.y-bike.p.y)>2.1||kind&&(kind==='bike')!==(bike.model===0))continue
      const d=(p.x-bike.p.x)**2+(p.z-bike.p.z)**2
      if(d<best){best=d;result=bike}
    }
    return result
  }
  take(scene:T.Scene,item:Vehicle){
    if(this.active)return false
    this.phase=0
    if(!item.body){
      let rigid=this.groups.get(item.model)
      if(!rigid){
        rigid=create(item.model,this.templates.get(item.model)!)
        this.groups.set(item.model,rigid)
      }
      item.body=rigid.body.clone()
      const parts=item.body.children[0].children as T.Group[]
      item.wheels=parts.slice(0,2)
      item.crank=parts[2]
      item.body.name=item.label+' · 使用中'
      for(const fn of item.remove)fn()
      item.remove.length=0
      scene.add(item.body)
    }
    this.world.vehicle(item.label)
    this.active=item
    return true
  }
  pose(p:T.Vector3,yaw:number,speed:number,dt:number,lean:number){
    const ride=this.active
    if(!ride)return
    const body=ride.body!
    point.set(0,0,-1).applyAxisAngle(up,yaw)
    const offset=ride.model?.548:.534
    const sample=(d:number)=>{
      const h=this.world.ground(p.x+point.x*d,p.z+point.z*d,p.y+.244)
      return Math.abs(h-p.y)<.218?h:p.y
    }
    const h=sample(offset),b=sample(-offset)
    body.position.copy(p)
    body.position.y=(h+b)*.5+.004
    body.rotation.set(Math.atan2(h-b,2*offset),yaw,lean,'YXZ')
    this.phase+=speed*dt/(ride.model?.239:.339)
    ride.wheels!.forEach(o=>o.rotation.z=-this.phase)
    ride.crank!.rotation.z=-this.phase*.36
  }
  park(){
    const ride=this.active
    if(!ride)return
    const body=ride.body!
    body.rotation.z=0
    ride.p.copy(body.position)
    ride.yaw=body.rotation.y
    body.updateMatrixWorld(true)
    this.world.vehicle(ride.label,new T.Matrix4().multiplyMatrices(body.children[0].matrixWorld,ride.home))
    this.active=undefined
  }
}
