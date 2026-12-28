import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {skyMix} from './light'
import {MIRROR} from '../lod/grove'

type Profile=[y:number,rx:number,rz:number,z?:number,x?:number][]
const up=new T.Vector3(0,1,0)
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const fabric=new T.MeshStandardMaterial({roughness:.86,vertexColors:true,side:T.DoubleSide})
const sphere=new T.SphereGeometry(1,14,9)
// Bake each group of rigid details into a single draw, keeping articulated pivots separate.
fabric.onBeforeCompile=shader=>{
  shader.uniforms.eSky=skyMix
  shader.fragmentShader='uniform vec4 eSky;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 litNormal=normalize(inverseTransformDirection(normal,viewMatrix));
    float cE=dot(litNormal,normalize(vec3(.37,.63,.73)));
    float rimE=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.);
    outgoingLight+=eSky.x*diffuseColor.rgb*(vec3(.44,.315,.267)*(.51+.49*cE)+vec3(.072,.094,.18));
    outgoingLight+=eSky.x*rimE*vec3(.047,.062,.109);
    #include <opaque_fragment>
  `)
}
export class Form{
  private batch:T.BufferGeometry[]=[]
  add(color:number,g:T.BufferGeometry){
    const geo=g.index?g.toNonIndexed():g
    if(geo.index===null&&geo!==g)g.dispose()
    geo.deleteAttribute('uv')
    const c=new T.Color(color),a=new Float32Array(geo.attributes.position.count*3)
    for(let i=0;i<a.length;i+=3)c.toArray(a,i)
    geo.setAttribute('color',new T.BufferAttribute(a,3))
    if(!geo.attributes.normal)geo.computeVertexNormals()
    this.batch.push(geo)
    return this
  }
  oval(color:number,x:number,y:number,z:number,w:number,h:number,d:number,turn=0){
    return this.add(color,sphere.clone().scale(w,h,d).rotateZ(turn).translate(x,y,z))
  }
  rod(color:number,a:T.Vector3,b:T.Vector3,r:number,r2=r,count=9){
    const g=new T.CylinderGeometry(r2,r,a.distanceTo(b),count)
    g.applyQuaternion(new T.Quaternion().setFromUnitVectors(up,b.clone().sub(a).normalize()))
    return this.add(color,g.translate(...a.clone().lerp(b,.5).toArray()))
  }
  lathe(color:number,rows:Profile,count=20){
    const xyz:number[]=[],idx:number[]=[]
    rows.forEach(([y,w,d,z=0,x=0],j)=>{
      for(let i=0;i<count;i++){
        const a=i*2*Math.PI/count
        xyz.push(x+w*Math.cos(a),y,z+Math.sin(a)*d)
        const p=j*count+i,q=j*count+(i+1)%count
        if(j)idx.push(p-count,p,q,q,q-count,p-count)
        if(i>1&&!j)idx.push(0,i-1,i)
        if(i>1&&j===rows.length-1)idx.push(p-i,p,p-1)
      }
    })
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
    g.setIndex(idx);g.computeVertexNormals()
    return this.add(color,g)
  }
  finish(parent:T.Object3D,mat=fabric){
    const g=mergeGeometries(this.batch)!
    this.batch.forEach(x=>x.dispose())
    this.batch=[]
    const m=new T.Mesh(g,mat)
    m.castShadow=m.receiveShadow=true;m.layers.enable(MIRROR)
    parent.add(m)
    return m
  }
}

