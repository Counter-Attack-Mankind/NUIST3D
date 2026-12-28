import {Box3,DoubleSide,Matrix3,Matrix4,Mesh,Object3D,Ray,Sphere,Triangle,Vector3} from 'three'
import {MeshBVH} from 'three-mesh-bvh'

export type Index={version:number,source:string,boundsHash:string,nodes:[number,string,string][]}
type Part={box:Box3,name:string,matrix:Matrix4,inverse:Matrix4,mesh:Mesh}
export type Hit={name:string,point:Vector3,normal:Vector3,depth:number}
const materialName=(m:Mesh)=>Array.isArray(m.material)?m.material[0].name:m.material.name
const cell=(x:number)=>Math.floor(x/12)
const normalMatrix=new Matrix3()
const down=new Vector3(0,-1,0)
const profile=new URLSearchParams(globalThis.location?.search??'').has('diag')
const trees=new WeakMap<Mesh['geometry'],MeshBVH>()
function tree({geometry}:Mesh){
  let t=trees.get(geometry)
  if(!t){
    const started=profile?performance.now():0
    t=new MeshBVH(geometry,{indirect:true})
    if(profile)performance.measure('BVH '+geometry.attributes.position.count,{start:started})
    trees.set(geometry,t)
  }
  return t
}

// Keep world transforms before instancing detaches the original GLB nodes.
export class World {
  private cells=new Map<number,Part[]>()
  private movable=new Map<string,{part:Part,original:Matrix4}[]>()
  constructor(data:Index,bounds:Float32Array,nodes:Object3D[],beds:Mesh[]){
    if(data.version!==2||bounds.length!==data.nodes.length*6)throw Error('请重新导出校园碰撞数据')
    const owners=new Set(nodes)
    data.nodes.forEach(([i,label,id],j)=>{
      const name=id&&!label.includes(id)?label+' #'+id:label
      const outer=new Box3(new Vector3().fromArray(bounds,j*6),new Vector3().fromArray(bounds,j*6+3))
      const node=nodes[i]
      if(!node||node.userData.name!==label)throw Error('GLB 与索引不一致 '+label)
      node.traverse(mesh=>{
        if(!(mesh instanceof Mesh))return
        // Child GLB nodes (library wings, etc.) have separate IDs and transforms.
        if(mesh!==node&&(mesh.parent!==node||owners.has(mesh)))return
        // Some legacy props combine rigid stairs with ornamental shrubs.
        // Leaf cards have transparent areas and would become solid invisible shelves
        // above the road. Keep all split trunk and branch primitives collidable.
        if(materialName(mesh)==='Tree'||materialName(mesh)==='plane_leaves_lod2')return
        const matrix=mesh.matrixWorld.clone(),inverse=matrix.clone().invert()
        const g=mesh.geometry
        if(!g.boundingBox)g.computeBoundingBox()
        const box=g.boundingBox.clone().applyMatrix4(matrix)
        if(!outer.intersectsBox(box.clone().expandByScalar(.01)))throw Error('模型与边界不符 '+name)
        const part=this.register(mesh,name,box,matrix,inverse)
        if(label.includes('B cycle-')){
          const row=this.movable.get(label)??[]
          row.push({part,original:matrix.clone()})
          this.movable.set(label,row)
        }
      })
    })
    for(const bed of beds)this.register(bed,bed.name,new Box3().setFromObject(bed),new Matrix4(),new Matrix4())
  }
  private register(mesh:Mesh,name:string,box:Box3,matrix:Matrix4,inverse:Matrix4){
    const part={box,matrix,inverse,mesh,name}
    this.index(part,true)
    return part
  }
  // A borrowed vehicle leaves both the parked instance batch and the collision grid.
  // The original matrix is immutable across repeated pick-up and parking cycles.
  vehicle(name:string,transform?:Matrix4){
    const parts=this.movable.get(name)
    if(!parts?.length)throw Error('缺少车辆碰撞体 '+name)
    for(const {part,original} of parts){
      this.index(part,false)
      if(!transform)continue
      part.matrix.multiplyMatrices(transform,original)
      part.inverse.copy(part.matrix).invert()
      part.box.copy(part.mesh.geometry.boundingBox!).applyMatrix4(part.matrix)
      this.index(part,true)
    }
  }
  private index(part:Part,add:boolean){
    const {box}=part
    for(let x=cell(box.min.x);x<=cell(box.max.x);x++)
      for(let z=cell(box.min.z);z<=cell(box.max.z);z++){
        const key=x*65536+z
        if(add){
          if(!this.cells.has(key))this.cells.set(key,[])
          this.cells.get(key)!.push(part)
        }else{
          const bin=this.cells.get(key)
          const i=bin?.indexOf(part)??-1
          if(bin&&i!==-1)bin.splice(i,1)
        }
      }
  }
  nearby(p:Vector3,r:number){
    const set=new Set<Part>()
    for(let x=cell(p.x-r);x<=cell(p.x+r);x++)
      for(let z=cell(p.z-r);z<=cell(p.z+r);z++)
        for(const part of this.cells.get(x*65536+z)??[])
          if(part.box.distanceToPoint(p)<=r)set.add(part)
    return set
  }
  ground(x:number,z:number,y=3.25){
    return this.surface(x,z,y).height
  }
  water(x:number,z:number){return this.surface(x,z,200,true).height}
  // Stop a line of sight at the first solid campus surface.
  occluded(origin:Vector3,dir:Vector3,distance:number){
    const mid=origin.clone().addScaledVector(dir,distance/2)
    const ray=new Ray(origin,dir),local=new Ray()
    for(const {mesh,box,inverse,matrix} of this.nearby(mid,distance/2+.01)){
      if(materialName(mesh)==='Water'||!ray.intersectsBox(box))continue
      const hit=tree(mesh).raycastFirst(local.copy(ray).applyMatrix4(inverse),DoubleSide)
      if(hit&&hit.point.applyMatrix4(matrix).distanceTo(origin)<distance)return true
    }
    return false
  }
  surface(x:number,z:number,y:number,waterOnly=false,normal?:Vector3){
    normal?.set(0,1,0)
    const origin=new Vector3(x,y,z),ray=new Ray()
    let floor=-Infinity,material=""
    for(const {mesh,box,inverse,matrix} of this.cells.get(cell(x)*65536+cell(z))??[]){
      if(waterOnly&&materialName(mesh)!=="Water")continue
      if(x<box.min.x||x>box.max.x||z<box.min.z||z>box.max.z||box.min.y>y||box.max.y<=floor)continue
      const hit=tree(mesh).raycastFirst(ray.set(origin,down).applyMatrix4(inverse),DoubleSide)
      if(hit){
        const h=hit.point.applyMatrix4(matrix).y
        if(h>floor){
          floor=h;material=materialName(mesh)
          if(normal&&hit.face)normal.copy(hit.face.normal).applyNormalMatrix(normalMatrix.getNormalMatrix(matrix))
        }
      }
    }
    return {height:floor,material}
  }
  // Broad phase in local space, narrow phase in metres even for nonuniform scales.
  triangles(p:Vector3,r:number,visit:(t:Triangle,name:string)=>void){
    const t=new Triangle(),s=new Sphere()
    for(const {mesh,inverse,matrix,name} of this.nearby(p,r)){
      if(materialName(mesh)==="Water")continue
      s.set(p,r).applyMatrix4(inverse)
      tree(mesh).shapecast({
        intersectsBounds:box=>box.intersectsSphere(s),
        intersectsTriangle:local=>{
          t.copy(local)
          t.a.applyMatrix4(matrix);t.b.applyMatrix4(matrix);t.c.applyMatrix4(matrix)
          visit(t,name)
          return false
        }
      })
    }
  }
  contact(p:Vector3,r:number):Hit|undefined{
    let best:Hit|undefined
    const q=new Vector3()
    this.triangles(p,r,(t,name)=>{
      const distance=t.closestPointToPoint(p,q).distanceTo(p)
      if(distance>=r||r-distance<=(best?.depth??0))return
      const normal=distance>1e-7?p.clone().sub(q).normalize():t.getNormal(new Vector3())
      best={name,point:q.clone(),normal,depth:r-distance}
    })
    return best
  }
  blocked(p:Vector3,r=.48){return !!this.contact(p,r)}
}
