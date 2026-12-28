import * as T from 'three'
import {GLTFLoader,type GLTF} from 'three/addons/loaders/GLTFLoader.js'
import {MIRROR} from '../lod/grove'
import {Mechanism,type Umbrella} from './umbrella'

const vec=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const quat=()=>new T.Quaternion()
const offset=vec(0,.01703,0)
const turn=quat().setFromAxisAngle(vec(0,1,0),Math.PI)
const axisX=vec(1)
const axisZ=vec(0,0,1)

// MPFB's 01 + 02 twist bones span one anatomical segment. Aim that entire
// chain at the analytical hinge instead of stretching the child's translation.
function bind(bone:T.Object3D){
  const position=bone.getWorldPosition(vec()).applyQuaternion(turn).add(offset)
  const parent=bone.parent!.getWorldQuaternion(quat()).premultiply(turn).invert()
  const rest=bone.getWorldQuaternion(quat()).premultiply(turn)
  return {position,set(delta:T.Quaternion,ancestor?:T.Quaternion){
    const q=bone.quaternion.copy(delta)
    if(ancestor)q.premultiply(inverse.copy(ancestor).invert())
    q.premultiply(parent).multiply(rest)
  }}
}
const inverse=quat(),axis=vec(),pole=vec(),hinge=vec(),toward=vec()
type Bone=(name:string)=>T.Object3D
function limb(bone:Bone,kind:'leg'|'arm',s:number){
  const a=bind(bone('upper'+kind+'01'))
  const b=bind(bone('lower'+kind+'01'))
  const end=bind(bone(kind==='arm'?'wrist':'foot'))
  const u=b.position.clone().sub(a.position),v=end.position.clone().sub(b.position)
  const l=u.length(),r=v.length(),upper=quat(),lower=quat()
  u.normalize();v.normalize()
  return {end:end.position,solve(target:T.Vector3,rotation:T.Quaternion,reach=0){
    axis.subVectors(target,a.position)
    const d=T.MathUtils.clamp(axis.length(),Math.abs(l-r)+.0001,l+r-.0001)
    axis.normalize()
    if(kind==='leg')pole.set(.045*s,0,-1)
    // The two-handed reach needs both elbows outside and in front of the
    // chest. The walking pole would fold a forearm back through the camera.
    else pole.set((.39+.75*reach)*s,-.75-.18*reach,.95-1.57*reach)
    pole.addScaledVector(axis,-pole.dot(axis)).normalize()
    const along=(l*l-r*r+d*d)/(2*d)
    hinge.copy(axis).multiplyScalar(along).addScaledVector(pole,Math.sqrt(Math.max(0,l*l-along*along)))
    upper.setFromUnitVectors(u,toward.copy(hinge).normalize())
    lower.setFromUnitVectors(v,toward.copy(axis).multiplyScalar(d).sub(hinge).normalize())
    a.set(upper);b.set(lower,upper);end.set(rotation,lower)
  }}
}

function hand(bone:Bone,s:number){
  const arm=limb(bone,'arm',s)
  const loosen=[.21,.182,.145,.226,.407]
  const fingers=Array.from({length:5},(_,i)=>Array.from({length:3},(_,j)=>{
    const node=bone('finger'+(i+1)+'-'+(j+1))
    return {node,rest:node.quaternion.clone()}
  }))
  // Palm points along -Z, thumb side up when the shaft is vertical.
  const knuckle=(i:number)=>fingers[i][0].node.getWorldPosition(vec()).applyQuaternion(turn).add(offset)
  const z=arm.end.clone().sub(knuckle(2)).normalize()
  const x=knuckle(1).sub(knuckle(4)).cross(z).normalize()
  const y=z.clone().cross(x)
  const basis=quat().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z)).invert()
  const thumb=fingers[0][0].node.getWorldQuaternion(quat()).premultiply(turn).premultiply(basis)
  const thumbAxis=axisZ.clone().applyQuaternion(thumb.invert())
  const thumbRoll=vec(0,1).applyQuaternion(thumb)
  const wrist=vec(),contact=vec(),q=quat(),rotation=quat()
  return (swing:number,run:number,air:number,bob:number,prop:Mechanism,state:Umbrella)=>{
    const grip=s===1?state.right:state.left
    const pitch=-1.156+.534*swing+.586*run+.361*air
    wrist.set(.255*s,.916+.073*Math.abs(swing)+.161*run+.122*air,-.117-.226*swing-.127*run)
    rotation.setFromAxisAngle(axisX,pitch)
    if(grip>0){
      const handle=q.copy(prop.root.quaternion)
      // The left wrist reaches the runner from below, with its thumb up.
      if(s<0)handle.multiply(inverse.setFromAxisAngle(axisX,1.035))
      rotation.slerp(handle,grip)
      // Keep the palm just outside the cylinder and wrap the fingers inward.
      contact.set(s===1?.034:-.03,0,s===1?.078:.09).applyQuaternion(handle)
        .add(s===1?prop.grip:prop.sleeve)
      wrist.lerp(contact,grip)
    }
    wrist.y-=bob
    arm.solve(wrist,rotation.multiply(basis),state.left)
    const curl=.121+.16*run+grip*(1-.16*run)
    for(let i=0;i<5;i++)for(let j=0;j<3;j++){
      const {node,rest}=fingers[i][j]
      const bend=i===0?(j===0?.32:.56):(j===0?.78:j===1?1.12:.79)
      node.quaternion.copy(rest).multiply(q.setFromAxisAngle(axisX,curl*bend*(1-loosen[i]*grip)))
      if(!i&&!j)node.quaternion
        .multiply(q.setFromAxisAngle(thumbRoll,s*grip*.685))
        .multiply(q.setFromAxisAngle(thumbAxis,-s*grip*.56))
    }
  }
}

export type Stride={
  phase:number,weight:number,run:number,air:number,bob:number,sway:number,
  forward:number,side:number,umbrella:Umbrella,
  floor?:(x:number,z:number)=>number
}

function leg(bone:Bone,s:number){
  const chain=limb(bone,'leg',s)
  const ankle=vec(),tilt=quat()
  return ({phase,weight,run,air,bob,forward,side,floor}:Stride)=>{
    const t=phase+(s===1?0:Math.PI)
    const lift=Math.max(0,Math.sin(t))*weight
    const step=Math.cos(t)*weight*(.269+.092*run)
    // The trailing foot closes towards the lead foot on side steps without
    // crossing it. Let the outward stride use the remaining leg reach.
    const x=s*Math.max(.08,.113-step*side*s*.62),z=step*forward+.072*s*air
    const heel=floor?.(x,z+.042)??0
    const toe=floor?.(x,z-.152)??0
    const slope=Math.atan2(toe-heel,.194)
    const angle=T.MathUtils.clamp(slope,-.34,.34)*(1-lift)-.234*lift-.21*air
    const y=chain.end.y+Math.max(heel,toe-.152*Math.sin(angle))-bob
    ankle.set(x,y+lift*(.137+.121*run)+air*(s===1?.119:.177),z)
    chain.solve(ankle,tilt.setFromAxisAngle(axisX,angle))
  }
}

export function bindStudent(student:GLTF,umbrella:GLTF){
  const root=student.scene,prop=new Mechanism(umbrella)
  root.updateMatrixWorld(true)
  const sides=[-1,1].map(s=>{
    const bone=(name:string)=>{
      const n=root.getObjectByName(name+(s===1?'R':'L')) // GLTFLoader strips the period.
      if(!n)throw Error('Missing student bone '+name)
      return n
    }
    return {s,foot:leg(bone,s),palm:hand(bone,s)}
  })
  root.quaternion.copy(turn)
  root.position.copy(offset)
  for(const group of [root,prop.root])group.traverse(m=>{
    if(m instanceof T.Mesh){
      m.castShadow=m.receiveShadow=true
      m.layers.enable(MIRROR)
      // The provided shoe albedo has black uppers. Retain its woven texture,
      // seams and sole contrast while lifting the base to off-white canvas.
      if(m.material instanceof T.MeshStandardMaterial&&m.material.name.endsWith('.shoes05')){
        m.material.onBeforeCompile=shader=>{
          shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
            #include <map_fragment>
            float canvasLuma=dot(diffuseColor.rgb,vec3(.2126,.7152,.0722));
            diffuseColor.rgb=vec3(.98,.935,.858)*(.12+.80*pow(canvasLuma,.245));
          `)
        }
      }
      if(m instanceof T.SkinnedMesh)m.frustumCulled=false
    }
  })
  return {root,prop,pose(stride:Stride){
    const {phase,weight,run,air,bob,sway,umbrella}=stride
    root.position.y=offset.y+bob
    prop.pose(umbrella,bob,sway)
    for(const {s,foot,palm} of sides){
      foot(stride)
      palm(Math.cos(phase)*weight*s,run,air,bob,prop,umbrella)
    }
  }}
}

export async function loadStudent(){
  const loader=new GLTFLoader()
  async function read(url:URL){
    const response=await fetch(url)
    if(!response.ok)throw Error('Failed to load '+url.pathname+' ('+response.status+')')
    return response.arrayBuffer()
  }
  const blocks=await Promise.all([
    read(new URL('../assets-local/student-0.bin',import.meta.url)),
    read(new URL('../assets-local/student-1.bin',import.meta.url)),
    read(new URL('../assets-local/student-2.bin',import.meta.url)),
    read(new URL('../assets-local/umbrella.bin',import.meta.url))
  ])
  const [student,umbrella]=await Promise.all([
    loader.parseAsync(await new Blob(blocks.slice(0,3)).arrayBuffer(),''),
    loader.parseAsync(blocks[3],'')
  ])
  return bindStudent(student,umbrella)
}
