import * as T from 'three'
import {isPaving} from './lighting/surfaces'
import {skyMix,flash,roadMirror} from './explore/light'
import {pumps} from './aerators'
import {MIRROR} from './lod/grove'
import {Reflector} from 'three/addons/objects/Reflector.js'
import type {World} from './world'
import {DataTexture,LinearFilter,LinearMipmapLinearFilter,RepeatWrapping,type MeshStandardMaterial} from 'three'

// The five surfaces share one low-resolution reflection pass at the nearest visible level.
const mirror=new Reflector(new T.PlaneGeometry(1,1),{textureWidth:512,textureHeight:288,multisample:0,clipBias:.001})
mirror.rotation.x=-Math.PI/2
const reflection={value:new T.Matrix4()},level={value:-999}
let last=-Infinity
const lastPosition=new T.Vector3(Infinity,0,0),lastView=new T.Quaternion()
const dir=new T.Vector3(),side=new T.Vector3()
let lastFov=0,lastRatio=0
// Reflected images are linear. Their shaders have a different render-target
// cache key from the ACES/sRGB output of the player camera.
export async function warmMirror(renderer:T.WebGLRenderer,scene:T.Scene,camera:T.PerspectiveCamera){
  const previous=renderer.getRenderTarget()
  try{
    renderer.setRenderTarget(mirror.getRenderTarget())
    await renderer.compileAsync(scene,camera)
  }finally{renderer.setRenderTarget(previous)}
}
const streets=new URLSearchParams(location.search).get('roadMirror')!=='off'
export function clearMirror(){
  roadMirror.eWetImage.value=null
  roadMirror.eWetLevel.value=-999
  last=-Infinity
  level.value=-999
  lastPosition.setScalar(Infinity)
}
let materialRef:MeshStandardMaterial
const rippleRange={value:54}
export function reflect(renderer:T.WebGLRenderer,scene:T.Scene,camera:T.PerspectiveCamera,world:World,prepare:(camera:T.PerspectiveCamera,level:number,foliage?:number,street?:boolean)=>void,policy:import("./renderperf/budget").Profile,wetness:number){
  rippleRange.value=54*policy.ripples
  const p=camera.position,move=lastPosition.distanceToSquared(p)
  const angle=1-Math.abs(lastView.dot(camera.quaternion))
  const lens=camera.fov!==lastFov||camera.aspect!==lastRatio
  if(!lens&&move<.0004&&angle<1.25e-7)return
  // Reproject during ordinary movement and refresh immediately after a jump
  // (including switching presets, turning around or teleporting via the map).
  // Reproject the previous wet street pass in world space. Fast turns and
  // teleports still refresh immediately, and lake cadence stays unchanged.
  const wetStreet=roadMirror.eWetImage.value!==null
  const refresh=wetStreet?Math.max(.186,policy.reflectionSeconds*1.58):policy.reflectionSeconds
  if(!lens&&move<5&&angle<.0024&&waterTime.value-last<refresh)return
  lastPosition.copy(p);lastView.copy(camera.quaternion)
  lastFov=camera.fov;lastRatio=camera.aspect
  dir.set(0,0,-1).applyQuaternion(camera.quaternion)
  side.set(1,0,0).applyQuaternion(camera.quaternion)
  last=waterTime.value
  roadMirror.eWetImage.value=null
  roadMirror.eWetLevel.value=-999
  level.value=-999
  if(p.y>58||!materialRef||dir.y>Math.sin(camera.fov*Math.PI/360)+.09)return
  // Include both flanks of the view. The centre ray alone repeatedly lost
  // narrow watercourses while driving on the bank.
  const span=Math.min(.84,Math.tan(camera.fov*Math.PI/360)*camera.aspect*.51)
  let y=-Infinity
  waterSearch: for(const offset of [0,span,-span])for(const d of [0,4,9,15,22,31,45,62,82,106]){
    if(d>policy.reflectionDistance)break
    if(offset&&d<4)continue
    const waterY=world.water(p.x+d*(dir.x+offset*side.x),p.z+d*(dir.z+offset*side.z))
    if(!Number.isFinite(waterY)||p.y<=waterY)continue
    y=level.value=waterY
    break waterSearch
  }
  if(!Number.isFinite(y)&&streets&&wetness>.24&&p.y<10){
    for(const d of [3,7,0]){
      const hit=world.surface(p.x+dir.x*d,p.z+dir.z*d,p.y)
      if(!isPaving(hit.material)||p.y-hit.height>10||p.y<=hit.height+.12)continue
      y=hit.height
      break
    }
  }
  if(Number.isFinite(y)){
    mirror.position.y=y
    mirror.updateMatrixWorld()
    prepare(camera,y,policy.foliage,level.value===-999)
    mirror.getReflectionCamera(camera).layers.set(MIRROR)
    const update=renderer.shadowMap.needsUpdate
    renderer.shadowMap.needsUpdate=false
    materialRef.visible=false
    try{
      mirror.onBeforeRender(renderer,scene,camera,mirror.geometry,materialRef,new T.Group())
      reflection.value.copy((mirror.material as T.ShaderMaterial).uniforms.textureMatrix.value)
        .multiply(mirror.matrixWorld.clone().invert())
    }finally{
      materialRef.visible=true
      renderer.shadowMap.needsUpdate=update
    }
    if(level.value===-999){
      roadMirror.eWetImage.value=mirror.getRenderTarget().texture
      roadMirror.eWetMatrix.value.copy(reflection.value)
      roadMirror.eWetLevel.value=y
    }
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
  material.color.setRGB(.037,.129,.087)
  material.roughness=.245
  material.metalness=0
  material.onBeforeCompile=shader=>{
    shader.uniforms.eSky=skyMix
    shader.uniforms.eFlash=flash
    shader.uniforms.uWaterTime=waterTime
    shader.uniforms.eRippleRange=rippleRange
    shader.uniforms.uPumpA={value:pumps[0]}
    shader.uniforms.uPumpB={value:pumps[1]}
    shader.uniforms.uSlopes={value:slopes}
    shader.uniforms.uMirror={value:mirror.getRenderTarget().texture}
    shader.uniforms.uReflect=reflection
    shader.uniforms.uLevel=level
    const varying='varying float vDepth; varying vec3 vWaterPoint;\n'
    shader.vertexShader='attribute float waterDepth;'+varying+shader.vertexShader.replace('#include <worldpos_vertex>',`
      #include <worldpos_vertex>
      vDepth=waterDepth;vWaterPoint=(modelMatrix*vec4(transformed,1.)).xyz;
    `)
    shader.fragmentShader=varying+'uniform vec4 eSky; uniform float eFlash; uniform sampler2D uMirror; uniform mat4 uReflect; uniform float uLevel; uniform float uWaterTime; uniform float eRippleRange; uniform vec2 uPumpA; uniform vec2 uPumpB; uniform sampler2D uSlopes;\n'+shader.fragmentShader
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
        float span=length(waterView);
        float flow=1.-smoothstep(-10.,-4.,vWaterPoint.y);
        float breeze=(.64+.14*flow)*(1.-.51*smoothstep(28.,168.,span));
        vec2 slope=(vec2(.088,.156)*swell.xy+vec2(.006,.021)*wave+vec2(-.004,.013)*fine)*breeze;
        float mist=0.;
        if(p.y>282. && p.y<348. && p.x< -539. && p.x> -577.){
          vec2 delta=p-(p.y<314.?uPumpA:uPumpB);
          float r=length(delta);
          float fall=1.-smoothstep(5.,11.,r);
          float crown=1.-smoothstep(0.,3.31,abs(r-5.43));
          float spray=sin(8.15*r-8.6*t+1.2*wave);
          slope+=delta/max(.01,r)*(.034*spray+.29*crown*swell.y)*fall;
          mist=fall*crown*(.12+.16*max(0.,fine+.55*spray))*(.71+.29*wave);
        }
        if(eSky.z>.0 && span<eRippleRange){
          vec2 cell=floor(p*3.4);
          vec2 at=fract(p*3.4)-.5;
          float age=fract(t*2.387+fract(dot(fract(cell*.571),vec2(79.31,17.817))));
          float ripples=sin(83.*length(at)-22.*age)*(1.-smoothstep(.2,.47,abs(length(at)-age*.38)))*(1.-age);
          slope+=at*ripples*eSky.z*.241*(1.-smoothstep(.25,.5,length(at)));
        }
        vec3 waterNormal=normalize(vec3(slope.x,1.,slope.y));
        float surface=step(.95,abs((normal*mat3(viewMatrix)).y));
        normal=mix(normal,mat3(viewMatrix)*waterNormal,surface);
        diffuseColor.rgb*=1.+.42*swell.z;
      `)
      .replace('#include <opaque_fragment>',`
        float facing=clamp(dot(normalize(waterView),waterNormal),0.,1.);
        float fresnel=.063+.691*pow(1.-facing,3.178);
        vec3 sky=mix(vec3(.25,.4,.49),vec3(.48,.597,.66),1.-facing);
        sky=mix(sky,vec3(.596,.247,.145),eSky.y);
        sky=mix(sky,vec3(.218,.236,.269),eSky.w);
        sky=mix(sky,vec3(.018,.036,.092),eSky.x)+eFlash*.38;
        vec4 proj=uReflect*vec4(vWaterPoint,1.);
        vec2 sampleAt=proj.xy/max(.001,proj.w)+slope*.292;
        if(abs(uLevel-vWaterPoint.y)<.08 && proj.w>0. && all(greaterThan(sampleAt,vec2(.001))) && all(lessThan(sampleAt,vec2(.999)))){
          vec2 edge=min(sampleAt,1.-sampleAt);
          float useMirror=smoothstep(0.,.062,min(edge.x,edge.y))*(1.-smoothstep(34.,58.,cameraPosition.y));
          vec3 image=texture2D(uMirror,sampleAt).rgb;
          sky=mix(sky,image*vec3(.89,.943,.877),useMirror);
        }
        float deep=smoothstep(.51,2.86,vDepth+.23*swell.z);
        // Slightly warmer ochre silt at the edge. The shallow canal stays
        // greener and less transparent than the sky reflected in open water.
        vec3 shallow=vec3(.118,.214,.131);
        vec3 tint=mix(shallow,mix(vec3(.032,.112,.077),vec3(.039,.094,.059),flow),deep);
        tint*=.98+.187*swell.z+.049*wave;
        tint*=mix(vec3(1.),vec3(.072,.092,.138),eSky.x);
        tint*=mix(vec3(1.),vec3(.843,.571,.479),eSky.y);
        outgoingLight=mix(outgoingLight*.37+tint*.81,sky,fresnel);
        outgoingLight=mix(outgoingLight,vec3(.734,.858,.846)*(1.-eSky.x*.901),mist);
        diffuseColor.a=clamp(.436+.434*deep+fresnel+.091*flow,.41,.986);
        if(!gl_FrontFacing){
          outgoingLight=vec3(.11,.35,.37)+.4*swell.zzz;
          diffuseColor.a=.81;
        }
        #include <opaque_fragment>
      `)
  }
}
