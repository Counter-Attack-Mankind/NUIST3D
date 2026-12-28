import * as T from 'three'

// Use the original spatial batches on the shadow layer. The eye and reflected
// image instead draw compact lists of visible trees at individual distances.
// Three r188 can select independent layers on the directional shadow camera.
export const SHADOW=1,MIRROR=2
type Block={mesh:T.InstancedMesh,model:T.BufferGeometry[],box:T.Box3,size:number,limit:number}
type SetOfTrees={
  source:T.InstancedMesh,center:T.Sphere[],size:Float32Array,tiers:Uint8Array,box:T.Box3,
  out:T.InstancedMesh[],mirror:T.InstancedMesh,max:number,limit:number
}

export function grove(root:T.Object3D,blocks:Block[],near:number,middle:number){
  const packs=new Map<string,{blocks:Block[],model:T.BufferGeometry[],material:T.Material,capacity:number}>()
  const source:T.Group=new T.Group()
  source.name='植被阴影'
  root.add(source)
  for(const b of blocks){
    const material=b.mesh.material as T.Material
    const key=b.model[0].uuid+'/'+material.uuid
    if(!packs.has(key))packs.set(key,{blocks:[],model:b.model,material,capacity:0})
    const pack=packs.get(key)!
    pack.blocks.push(b)
    pack.capacity+=b.mesh.count
    b.mesh.layers.set(SHADOW)
    source.add(b.mesh)
  }
  const sets:SetOfTrees[]=[],eye:T.InstancedMesh[]=[],image:T.InstancedMesh[]=[]
  const matrix=new T.Matrix4(),bounds=new T.Box3(),extent=new T.Vector3()
  for(const {blocks,model,material,capacity} of packs.values()){
    const instance=(g:T.BufferGeometry,mirror:boolean)=>{
      const m=new T.InstancedMesh(g,material,capacity)
      m.name='植被 · '+material.name
      m.castShadow=false
      m.receiveShadow=!mirror
      m.layers.set(mirror?MIRROR:0)
      m.instanceMatrix.setUsage(T.DynamicDrawUsage)
      m.frustumCulled=false
      m.visible=false
      m.boundingSphere=new T.Sphere(new T.Vector3(),3000)
      root.add(m)
      if(mirror)image.push(m)
      else eye.push(m)
      return m
    }
    const out=model.map(g=>instance(g,false)),mir=instance(model[2],true)
    const box=new T.Box3()
    for(const geo of model){
      if(!geo.boundingBox)geo.computeBoundingBox()
      box.union(geo.boundingBox!)
    }
    for(const b of blocks){
      const n=b.mesh.count
      const center:T.Sphere[]=[],size=new Float32Array(n),tiers=new Uint8Array(n)
      tiers.fill(255)
      const outer=new T.Box3()
      let max=0
      for(let i=0;i<n;i++){
        b.mesh.getMatrixAt(i,matrix)
        bounds.copy(box).applyMatrix4(matrix)
        bounds.getSize(extent)
        size[i]=T.MathUtils.clamp(extent.y/9,.6,1.45)
        max=Math.max(max,extent.y)
        outer.union(bounds)
        center.push(bounds.getBoundingSphere(new T.Sphere()))
      }
      sets.push({source:b.mesh,center,size,tiers,box:outer,out,mirror:mir,limit:b.limit,
        max:T.MathUtils.clamp(140+76*max,205,1080)})
    }
  }
  const projection=new T.Matrix4(),frustum=new T.Frustum()
  const prev=new T.Matrix4().makeScale(0,0,0)
  let last=0
  let lastFoliage=1
  function update(camera:T.PerspectiveCamera,scale:number,level?:number,foliage=1){
    const mirror=level!==undefined,p=camera.position
    const outputs=mirror?image:eye
    projection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    if(!mirror){
      if(prev.equals(projection)&&last===scale&&lastFoliage===foliage)return
      lastFoliage=foliage
      prev.copy(projection);last=scale
    }
    const height=level??0
    if(mirror){
      // Mirroring world Y about the surface is equivalent to the reflected view.
      const e=projection.elements
      for(let i=0;i<4;i++){e[12+i]+=2*height*e[4+i];e[4+i]*=-1}
    }
    frustum.setFromProjectionMatrix(projection)
    for(const m of outputs)m.count=0
    const range=Math.sqrt(scale)
    for(const b of sets){
      if(!b.source.visible||!frustum.intersectsBox(b.box))continue
      const cutoff=mirror?Math.min(245,b.max*.52):b.max*range
      if(b.box.distanceToPoint(p)>cutoff)continue
      const array=b.source.instanceMatrix.array
      for(let i=0;i<b.center.length;i++){
        const sphere=b.center[i]
        if(!frustum.intersectsSphere(sphere))continue
        const d=sphere.distanceToPoint(p)
        if(d>cutoff)continue
        const u=d/(scale*b.size[i]),previous=b.tiers[i]
        const tier=u<near*(previous===0?1.1:1)?0:u<middle*foliage*(previous<=1?1.1:1)?1:2
        if(!mirror)b.tiers[i]=tier
        if(tier>b.limit)continue
        // Retain the middle-distance silhouette through the original 120 m
        // split. Only nested whole cards beyond 300 m can enter a fourth level.
        const distant=!mirror&&tier===2&&b.out.length>3&&d>Math.max(290,scale*(previous===3?345:385))
        if(distant)b.tiers[i]=3
        const m=mirror?b.mirror:b.out[distant?3:tier]
        const idx=m.count++*16,dest=m.instanceMatrix.array
        for(let j=0;j<16;j++)dest[idx+j]=array[i*16+j]
      }
    }
    for(const m of outputs){
      m.visible=m.count>0
      if(!m.visible)continue
      m.instanceMatrix.clearUpdateRanges()
      m.instanceMatrix.addUpdateRange(0,m.count*16)
      m.instanceMatrix.needsUpdate=true
    }
  }
  return update
}

