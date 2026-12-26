import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'
import type {World} from './world'
import {DataTexture,LinearFilter,LinearMipmapLinearFilter,RepeatWrapping,type MeshStandardMaterial} from 'three'

// The five surfaces share one low-resolution reflection pass at the nearest visible level.
const mirror=new Reflector(new T.PlaneGeometry(1,1),{textureWidth:512,textureHeight:288,multisample:0,clipBias:.001})
mirror.rotation.x=-Math.PI/2
const reflection={value:new T.Matrix4()},level={value:-999}
let last=-Infinity
let materialRef:MeshStandardMaterial
export function reflect(renderer:T.WebGLRenderer,scene:T.Scene,camera:T.PerspectiveCamera,world:World){
  const p=camera.position,dir=camera.getWorldDirection(new T.Vector3())
  if(waterTime.value-last<.095)return
  last=waterTime.value
  level.value=-999
  if(p.y>45||!materialRef)return
  for(const d of [0,5,12,21,34,50,75,100]){
    const y=world.water(p.x+d*dir.x,p.z+d*dir.z)
    if(!Number.isFinite(y)||p.y<=y)continue
    level.value=y
    mirror.position.y=y
    mirror.updateMatrixWorld()
    materialRef.visible=false
    try{
      mirror.onBeforeRender(renderer,scene,camera,mirror.geometry,materialRef,new T.Group())
      reflection.value.copy((mirror.material as T.ShaderMaterial).uniforms.textureMatrix.value)
        .multiply(mirror.matrixWorld.clone().invert())
    }finally{materialRef.visible=true}
    break
  }
}
export const waterTime={value:0}

// Periodic height field filtered before differentiation. Mipmaps soften distant ripples.
function makeSlopes(){
  const size=128
  let seed=7241
  let h=Float32Array.from({length:size*size},()=>{
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    return seed/4294967296
  })
  const sample=(i:number,x:number,y:number)=>
    h[((i+x)&127)+(((i>>7)+y)&127)*size]
  for(let k=0;k<4;k++){
    h=h.map((v,i)=>(4*v+sample(i,-1,0)+sample(i,1,0)+sample(i,0,-1)+sample(i,0,1))/8)
  }
  const bytes=new Uint8ClampedArray(size*size*4)
  h.forEach((v,i)=>{
    bytes[4*i]=128+410*(sample(i,1,0)-sample(i,-1,0))
    bytes[4*i+1]=128+410*(sample(i,0,1)-sample(i,0,-1))
    bytes[4*i+2]=255*v
    bytes[4*i+3]=255
  })
  const map=new DataTexture(new Uint8Array(bytes.buffer),size,size)
  map.wrapS=map.wrapT=RepeatWrapping
  map.magFilter=LinearFilter
  map.minFilter=LinearMipmapLinearFilter
  map.generateMipmaps=true
  map.needsUpdate=true
  return map
}
const slopes=makeSlopes()

export function inlandWater(material:MeshStandardMaterial){
  materialRef=material
  material.transparent=true
  material.side=T.DoubleSide
  material.forceSinglePass=true
  material.depthWrite=false
  material.color.setRGB(.021,.112,.092)
  material.roughness=.18
  material.metalness=0
  material.onBeforeCompile=shader=>{
    shader.uniforms.uWaterTime=waterTime
    shader.uniforms.uSlopes={value:slopes}
    shader.uniforms.uMirror={value:mirror.getRenderTarget().texture}
    shader.uniforms.uReflect=reflection
    shader.uniforms.uLevel=level
    const varying='varying float vDepth; varying vec3 vWaterPoint;\n'
    shader.vertexShader='attribute float waterDepth;'+varying+shader.vertexShader.replace('#include <worldpos_vertex>',`
      #include <worldpos_vertex>
      vDepth=waterDepth;vWaterPoint=(modelMatrix*vec4(transformed,1.)).xyz;
    `)
    shader.fragmentShader=varying+'uniform sampler2D uMirror; uniform mat4 uReflect; uniform float uLevel; uniform float uWaterTime; uniform sampler2D uSlopes;\n'+shader.fragmentShader
      .replace('#include <normal_fragment_maps>',`
        #include <normal_fragment_maps>
        vec3 waterView=cameraPosition-vWaterPoint;
        vec2 p=vWaterPoint.xz;
        float t=uWaterTime;
        float wave=sin(dot(p,vec2(2.8,6.2))-t*2.3+1.3*sin(p.x*.9+t*.46));
        float fine=sin(dot(p,vec2(-5.9,13.7))-t*3.1+wave*.9);
        // Adapted from three r188 Water.js getNoise (MIT, see /three-LICENSE.txt).
        // The drift follows the main canal in world space. This is visual flow only.
        vec2 uv=(p-t*vec2(.029,.107))*13.;
        float time=t*.19;
        vec2 uv0=uv/103.+time*vec2(1./17.,1./29.);
        vec2 uv1=uv/107.-time*vec2(-1./19.,1./31.);
        vec2 uv2=uv/vec2(893.,983.)+time*vec2(1./101.,1./97.);
        vec2 uv3=uv/vec2(391.,327.)-time*vec2(1./109.,-1./113.);
        vec3 swell=(texture2D(uSlopes,uv0).rgb+texture2D(uSlopes,uv1).rgb+
                    texture2D(uSlopes,uv2).rgb+texture2D(uSlopes,uv3).rgb)*.5-1.;
        vec2 slope=vec2(.095,.16)*swell.xy+vec2(.008,.024)*wave+vec2(-.005,.013)*fine;
        vec3 waterNormal=normalize(vec3(slope.x,1.,slope.y));
        float surface=step(.95,abs((normal*mat3(viewMatrix)).y));
        normal=mix(normal,mat3(viewMatrix)*waterNormal,surface);
        diffuseColor.rgb*=1.+.42*swell.z;
      `)
      .replace('#include <opaque_fragment>',`
        float facing=clamp(dot(normalize(waterView),waterNormal),0.,1.);
        float fresnel=.11+.78*pow(1.-facing,3.);
        vec3 sky=vec3(.50,.69,.84);
        vec4 proj=uReflect*vec4(vWaterPoint,1.);
        vec2 sampleAt=proj.xy/max(.001,proj.w)+slope*.22;
        if(abs(uLevel-vWaterPoint.y)<.08 && proj.w>0. && all(greaterThan(sampleAt,vec2(.001))) && all(lessThan(sampleAt,vec2(.999)))){
          sky=texture2D(uMirror,sampleAt).rgb;
        }
        float deep=smoothstep(.55,2.95,vDepth);
        vec3 tint=mix(vec3(.09,.29,.22),vec3(.009,.061,.072),deep);
        outgoingLight=mix(outgoingLight*.42+tint*.66,sky,fresnel);
        diffuseColor.a=clamp(.23+.51*deep+fresnel,.28,.98);
        if(!gl_FrontFacing){
          outgoingLight=vec3(.11,.35,.37)+.4*swell.zzz;
          diffuseColor.a=.81;
        }
        #include <opaque_fragment>
      `)
  }
}
