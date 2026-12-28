import * as T from 'three'

type Wall={owner:T.Mesh,x:number,z:number,lo:number,hi:number,tx:number,tz:number,w:number,score:number}
type Target={mesh:T.Mesh,c:T.Vector3,h:T.Vector3,r:number}
const v=()=>new T.Vector3()

// Accept only complete, vertical, opaque rectangles. A shared diagonal must
// divide four rectangular corners into two triangles, so doors and arcades
// represented by actual mesh openings cannot be filled in by the test.
function walls(mesh:T.Mesh,box:T.Box3,out:Wall[]){
  const g=mesh.geometry,m=mesh.material
  if(mesh instanceof T.InstancedMesh||Array.isArray(m)||m.transparent||m.side!==T.DoubleSide||
     m.alphaTest||!m.depthWrite||m.opacity!==1||!(m instanceof T.MeshStandardMaterial)||m.wireframe||!g.index||g.groups.length||
     g.drawRange.start!==0||Number.isFinite(g.drawRange.count)||box.max.y-box.min.y<3)return
  const pos=g.getAttribute('position'),index=g.index
  const a=v(),b=v(),c=v(),d=v()
  const same=(u:T.Vector3,v:T.Vector3)=>Math.abs(u.x-v.x)+Math.abs(u.z-v.z)<.0005
  for(let i=0;i+5<index.count;i+=3){
    const ia=index.getX(i),ib=index.getX(i+1),ic=index.getX(i+2)
    a.fromBufferAttribute(pos,ia).applyMatrix4(mesh.matrixWorld)
    b.fromBufferAttribute(pos,ib).applyMatrix4(mesh.matrixWorld)
    c.fromBufferAttribute(pos,ic).applyMatrix4(mesh.matrixWorld)
    let mask=0,extra=-1
    const lo=Math.min(a.y,b.y,c.y),hi=Math.max(a.y,b.y,c.y)
    if(hi-lo<3)continue
    for(let j=i+3;j<i+6;j++){
      const k=index.getX(j)
      if(k===ia)mask|=1
      else if(k===ib)mask|=2
      else if(k===ic)mask|=4
      else extra=k
    }
    if(extra<0||(mask!==3&&mask!==5&&mask!==6))continue
    d.fromBufferAttribute(pos,extra).applyMatrix4(mesh.matrixWorld)
    const p=mask===6?b:a,q=mask===3?b:c,t=mask===3?c:mask===5?b:a
    if(Math.abs(Math.abs(p.y-q.y)-(hi-lo))>.0005)continue
    const u=same(p,t)?t:d,s=u===t?d:t
    if(!same(p,u)||!same(q,s)||Math.abs(u.y-q.y)>.0005||Math.abs(s.y-p.y)>.0005)continue
    const w=Math.hypot(q.x-p.x,q.z-p.z)
    if(w<5||w*(hi-lo)<46)continue
    out.push({owner:mesh,x:p.x,z:p.z,lo,hi,tx:(q.x-p.x)/w,tz:(q.z-p.z)/w,w,score:0})
    i+=3
  }
}

const disabled=new URLSearchParams(location.search).get('occlusion')==='off'
export function visibility(root:T.Object3D){
  const faces:Wall[]=[],targets:Target[]=[],hidden:T.Mesh[]=[],pending:T.Mesh[]=[]
  const prev=v().setScalar(Infinity)
  if(!disabled)root.traverse(o=>{
    if(!(o instanceof T.Mesh)||o.children.length||o instanceof T.SkinnedMesh||o.morphTargetInfluences)return
    const inst=o instanceof T.InstancedMesh,src=inst?o:o.geometry
    if(!src.boundingBox)src.computeBoundingBox()
    const box=src.boundingBox.clone().applyMatrix4(o.matrixWorld)
    if(box.isEmpty())return
    const h=box.getSize(v()).multiplyScalar(.5)
    if(inst)h.addScalar(2) // low-detail leaf cards are larger than their immediate counterparts
    const r=h.length()
    if(r<136)targets.push({mesh:o,c:box.getCenter(v()),h,r})
    if(h.y>1.5&&!inst)walls(o,box,faces)
  })
  const candidates:Wall[]=[]
  const sides=Array.from({length:4},v)
  function find(p:T.Vector3){
    hidden.length=candidates.length=0
    for(const a of faces){
      if(!a.owner.visible)continue
      const x=p.x-a.x,z=p.z-a.z,u=x*a.tx+z*a.tz
      const d=Math.abs(x*a.tz-z*a.tx)
      const r=d*d+Math.max(0,-u,u-a.w)**2+Math.max(0,p.y-a.hi,a.lo-p.y)**2
      if(d<2||r>149*149)continue
      a.score=(a.hi-a.lo)*a.w*d/((1+r)*Math.sqrt(r))
      if(a.score>.025)candidates.push(a)
    }
    if(!candidates.length)return
    candidates.sort((a,b)=>b.score-a.score)
    // Side planes of a pyramid through the observer and each wall edge.
    // The inset bounds camera motion until the next evaluation, even at oblique angles.
    let count=0
    for(const a of candidates.slice(0,24)){
      const {tx,tz,w}=a,x=p.x-a.x,z=p.z-a.z,u=x*tx+z*tz
      const d=Math.abs(x*tz-z*tx),sgn=x*tz-z*tx>0?-1:1,nx=sgn*tz,nz=-sgn*tx
      const inset=(offset:number)=>offset-.38*Math.hypot(1,offset/d)
      const l=inset(u),r=inset(w-u),b=inset(p.y-a.lo),t=inset(a.hi-p.y)
      if(l+r<=0||b+t<=0)continue
      sides[0].set(nx*l+tx*d,0,nz*l+tz*d).normalize()
      sides[1].set(nx*r-tx*d,0,nz*r-tz*d).normalize()
      sides[2].set(nx*b,d,nz*b).normalize()
      sides[3].set(nx*t,-d,nz*t).normalize()
      for(const v of sides){planes[count++]=v.x;planes[count++]=v.y;planes[count++]=v.z}
      planes[count++]=nx;planes[count++]=nz;planes[count++]=d+2
    }
    for(const {mesh,c,h,r} of targets){
      if(!mesh.visible||c.distanceToSquared(p)<(266+r)**2)continue
      const x=c.x-p.x,y=c.y-p.y,z=c.z-p.z
      // A box must be on the far side of the wall and inside all four side planes.
      outer:for(let i=0;i<count;i+=15){
        const a=planes[i+12],b=planes[i+13]
        if(x*a+z*b-planes[i+14]<=h.x*Math.abs(a)+h.z*Math.abs(b))continue
        for(let j=i;j<i+12;j+=3){
          const u=planes[j],v=planes[j+1],w=planes[j+2]
          if(x*u+y*v+z*w<=h.x*Math.abs(u)+h.y*Math.abs(v)+h.z*Math.abs(w)+.46)continue outer
        }
        hidden.push(mesh);break
      }
    }
  }
  const planes=new Float64Array(24*15)
  const stats={walls:faces.length,hidden:0}
  function hide(p:T.Vector3){
    if(prev.distanceToSquared(p)>.04){prev.copy(p);find(p)}
    for(const o of hidden)if(o.visible){o.visible=false;pending.push(o)}
    stats.hidden=pending.length
  }
  function restore(){
    for(const o of pending)o.visible=true
    pending.length=0
  }
  return {hide,restore,stats}
}
