import * as T from 'three'
import heads from './lamps.json'
import {LampPair} from '../lighting/pair'
import {isRoom,isPaving,isMarking} from '../lighting/surfaces'
import {MIRROR} from '../lod/grove'

// Fixed lamp positions come from the actual mesh inventory in Blender metres.
// Map the diffuse pools once, leaving local specular accents to the nearest fixtures.
const W=2304,H=1536
const lamps=heads.map(([x,y,z,kind])=>({p:new T.Vector3(x,z,-y),kind}))
// Split east and tunnel receivers from upper pavement to limit light leaking across decks.
const field=new Uint8Array(W*H*2)
for(const {p,kind} of lamps){
  const radius=[13.4,21,7.3,7.7][kind]
  const a=p.x+W/2,b=p.z+H/2
  for(let y=Math.max(0,Math.floor(b-radius));y<=Math.min(H-1,b+radius);y++)
    for(let x=Math.max(0,Math.floor(a-radius));x<=Math.min(W-1,a+radius);x++){
      const r=((x+.5-a)**2+(y+.5-b)**2)/(radius*radius)
      if(r>=1)continue
      const light=(1-r)**2/(1+6.2*r)
      const site=(x+y*W)*2+Number(p.y<0)
      field[site]=Math.min(255,field[site]+Math.round(light*234))
    }
}
const map=new T.DataTexture(field,W,H,T.RGFormat)
map.magFilter=map.minFilter=T.LinearFilter
map.needsUpdate=true
export const skyMix={value:new T.Vector4(0,0,0,0)} // night, sunset, rain, cloud
export const flash={value:0}
export const pool={value:map}
export const seconds={value:0}
export const roadMirror={
  eWetImage:{value:null as T.Texture|null},
  eWetMatrix:{value:new T.Matrix4()},
  eWetLevel:{value:-999}
}
const near={value:[new T.Vector4(0,0,0,0),new T.Vector4(0,0,0,0)]}
const water={value:new T.Vector3()}
const hits={value:Array.from({length:8},()=>new T.Vector4(0,0,1,0))}
const hour={value:21}
let driven=false
const unit=(x:number)=>Number.isFinite(x)?T.MathUtils.clamp(x,0,1):0

// Called once by render.ts after climate advances, before mirror and direct passes.
export function setSurface(rainRate:number,wetness:number,puddleDepth:number,impacts?:T.Vector4[],campusHour=21){
  driven=true
  water.value.set(unit(rainRate),unit(wetness),unit(puddleDepth))
  hour.value=campusHour
  for(let i=0;i<hits.value.length;i++){
    const hit=impacts?.[i]
    if(hit&&hit.z>=0&&hit.z<1&&hit.w>0)hits.value[i].copy(hit)
    else hits.value[i].w=0
  }
}
const prefix=`
 uniform vec4 eSky;
 uniform float eFlash;
 uniform float eTime;
 uniform vec4 eBulb[2];
 uniform vec3 eWater;
 uniform vec4 eHit[8];
 uniform float eHour;
 uniform float eFinish;
 uniform sampler2D eLamp;
 varying vec3 ePosition;
 float haloHash(vec2 p){
   vec3 n=fract(p.xyx*vec3(.11467,.1037,.0973));
   n+=dot(n,n.yzx+32.71);
   return fract((n.x+n.y)*n.z);
 }`
const common=`
 vec3 evNormal=normalize(inverseTransformDirection(normal,viewMatrix));
 vec3 eyeDir=normalize(cameraPosition-ePosition);
 float facingE=clamp(dot(eyeDir,evNormal),0.,1.);
 float hE=ePosition.y+10.*smoothstep(298.,354.,ePosition.x);
 float warmE=max(eSky.x,.57*eSky.y);
 vec2 poolsE=texture2D(eLamp,ePosition.xz/vec2(2304.,1536.)+.5).rg;
 float lampE=mix(poolsE.g,poolsE.r,smoothstep(-6.5,-3.5,ePosition.y));
 lampE*=warmE*(1.-smoothstep(1.65,7.5,hE));
 vec3 lampCol=vec3(1.,.667,.342);
 outgoingLight+=lampCol*lampE*(diffuseColor.rgb*.955+.011);
`
const facadeWash=`
 // Reference 21. Warm light falls down from the cornice of the low lakeside wing.
 if(ePosition.x< -559.&&ePosition.x> -660.&&ePosition.z>281.&&ePosition.z<408.){
   float off=abs(ePosition.y-23.636);
   float u=dot(ePosition.xz,vec2(.437,-.9));
   float rhythm=abs(fract(u/4.23)-.5);
   float fan=1.-smoothstep(.09,.474,rhythm/(1.+off*.17));
   float falloff=exp(-.434*off)*(.406+fan*.97);
   float rim=(1.-smoothstep(.09,.47,off))*.516;
   outgoingLight+=vec3(1.52,.89,.324)*warmE*(falloff+rim)*(.39+diffuseColor.rgb);
 }
`
const ground=`
 // The projection mask is an estimate of local hollows, not surveyed drainage.
 vec3 slopeE=cross(dFdx(ePosition),dFdy(ePosition));
 float flatE=abs(slopeE.y)/max(length(slopeE),1e-10);
 if(eWater.y>.001 && evNormal.y>.52 && hE<4.5){
   vec2 drift=ePosition.xz;
   vec2 low=drift*.341,fr=fract(low);
   fr=fr*fr*(3.-2.*fr);
   float streak=mix(mix(haloHash(floor(low)),haloHash(floor(low)+vec2(1,0)),fr.x),
     mix(haloHash(floor(low)+vec2(0,1)),haloHash(floor(low)+vec2(1)),fr.x),fr.y);
   float basinE=streak+.08*sin(dot(drift,vec2(2.37,.88)));
   float waterFilm=smoothstep(.85,1.06,basinE+eWater.z*.49)*smoothstep(.992,.999,flatE)*eWater.z;
   float wetDistance=length(cameraPosition-ePosition);
   vec2 normalE=vec2(0.);
   if(wetDistance<8.&&waterFilm>.001){
     for(int j=0;j<8;j++){
       vec4 hitE=eHit[j];
       if(hitE.w<=0.)continue;
       vec2 deltaE=drift-hitE.xy;
       float rE=length(deltaE);
       float waveE=rE-.197*hitE.z;
       float ampE=(1.-smoothstep(0.,.054,abs(waveE)))*(1.-hitE.z)*hitE.w;
       normalE+=deltaE/max(rE,.001)*sin(waveE*141.)*ampE*.17;
     }
     normalE*=1.-smoothstep(6.,8.,wetDistance);
   }
   if(wetDistance<25.&&waterFilm>.001){
     vec2 wave=sin(mat2(5.7,7.1,-8.1,4.3)*drift+vec2(2.1,-2.7)*eTime+streak*6.);
     normalE+=wave*(.003+.015*eWater.x)*(1.-smoothstep(14.,25.,wetDistance));
   }
   vec3 nE=normalize(mix(evNormal,vec3(normalE.x,1.,normalE.y),waterFilm*.91));
   vec3 reflectionE=reflect(-eyeDir,nE);
   float grazingE=pow(1.-clamp(dot(eyeDir,nE),0.,1.),3.);
   float shine=(.052+.948*grazingE)*(.24+.76*waterFilm);
   vec3 wetSky=mix(vec3(.25,.32,.43),vec3(.026,.051,.106),eSky.x);
   wetSky*=.22+.78*smoothstep(-.015,.23,reflectionE.y);
   // The same projective pass as the lake. Only blend on matching decks.
   if(abs(eWetLevel-ePosition.y)<.085 && wetDistance<42. && flatE>.992){
     vec4 uvE=eWetMatrix*vec4(ePosition,1.);
     vec2 roadUV=uvE.xy/max(.001,uvE.w);
     roadUV+=normalE*.19+evNormal.xz*.034;
     vec2 marginE=min(roadUV,1.-roadUV);
     float maskE=smoothstep(.005,.08,min(marginE.x,marginE.y));
     maskE*=(1.-smoothstep(20.,42.,wetDistance))*(1.-smoothstep(.038,.085,abs(ePosition.y-eWetLevel)));
     vec3 envE=texture2D(eWetImage,roadUV).rgb;
     wetSky=mix(wetSky,min(envE,vec3(1.35)),maskE*.91);
     shine+=maskE*(.057+.18*grazingE)*(.25+.75*streak);
   }
   vec3 specularE=vec3(0.);
   for(int i=0;i<2;i++){
     vec3 d=eBulb[i].xyz-ePosition;
     float highlight=clamp(dot(d,reflectionE)*inversesqrt(max(.0001,dot(d,d))),0.,1.);
     specularE+=lampCol*eBulb[i].w*pow(highlight,25.+waterFilm*34.)*54./(9.+dot(d,d));
   }
   float wet=eWater.y*smoothstep(.47,.98,evNormal.y)*eFinish;
   outgoingLight=mix(outgoingLight,outgoingLight*(.72-.19*waterFilm)+shine*wetSky+
      warmE*specularE*(.37+.61*waterFilm),wet);
 }
`
const glass=`
 // Skylight probes in the base scene were captured in daylight. Dim these reflections
 // as the sun sets. Windows share light by floor and room along the dominant wall axis.
 vec2 facade=abs(evNormal.x)>abs(evNormal.z)?ePosition.zx:ePosition.xz;
 float levelE=floor((hE-.26)/3.36);
 vec2 room=vec2(floor(facade.x/3.57)+floor(facade.y*.43)*109.,levelE);
 float choice=haloHash(room+77.);
 vec3 interior=mix(vec3(1.,.589,.258),vec3(.664,.818,1.),haloHash(room+3.1));
 float shadeE=mix(.65,1.,smoothstep(.0,.086,abs(fract(facade.x*.623)-.5)));
 float blind=smoothstep(.41,.55,choice)*(1.-smoothstep(.3,.78,abs(evNormal.y)));
 outgoingLight*=mix(vec3(1.),vec3(1.13,.78,.595),eSky.y);
 outgoingLight*=1.-.907*eSky.x;
 // Fixed rooms have different bedtimes. Fade across the midnight seam.
 float clockE=eHour<10.?eHour+24.:eHour;
 float closeE=21.8+3.8*haloHash(room+38.4);
 float nightOwl=step(.885,haloHash(room+9.));
 float awakeE=mix(1.-smoothstep(closeE-.25,closeE+.25,clockE),1.,nightOwl);
 float wakeE=29.2+1.4*haloHash(room+16.);
 awakeE=max(awakeE,smoothstep(wakeE-.3,wakeE+.3,clockE));
 // A recessed diffuse layer behind the glass, with a stable mask at room edges.
 vec2 panelE=vec2(facade.x/3.57,(hE-.26)/3.36);
 float parallaxE=abs(evNormal.x)>abs(evNormal.z)?eyeDir.z:eyeDir.x;
 vec2 innerE=fract(panelE)-vec2(parallaxE,eyeDir.y)*.101/max(facingE,.23);
 vec2 edgeE=smoothstep(vec2(0.),vec2(.1),min(innerE,1.-innerE));
 float recessE=mix(1.,.37+.63*edgeE.x*edgeE.y,1.-smoothstep(22.,60.,length(cameraPosition-ePosition)));
 outgoingLight+=interior*shadeE*blind*warmE*awakeE*recessE*(.14+choice*choice*.493);
`
export function localLight(materials:Set<T.MeshStandardMaterial>){
  for(const mat of materials){
    const name=mat.name
    if(name==='Water')continue
    const parked=mat.userData.surfaceRole==='parked-pane'
    const window=!parked&&isRoom(name)
    const floor=isPaving(name)
    const rail=name==='E12 gallery glass'
    const fence=name==='E12 brushed steel'
    const wood=name==='E12 bank timber'
    const foliage=/leaves|leaf|柳叶|柳梢|bark|needles|leaflet|扇叶|blossom/.test(name)
    const lit=/tunnel lamp|灯罩/.test(name)
    if(!parked&&!window&&!floor&&!rail&&!fence&&!foliage&&!lit&&!/wall|stone|granite|ivory|plaster|漆|墙|VPaint|VBlock|enamel|Grass|草|silver|satin|pearl|porcelain|lin grey/i.test(name))continue
    if(rail){mat.side=T.DoubleSide;mat.depthWrite=false;mat.forceSinglePass=true}
    if(wood&&mat.map)mat.map.anisotropy=6
    const original=mat.onBeforeCompile
    const key=mat.customProgramCacheKey()
    mat.customProgramCacheKey=()=>key+'-evening-v3-'+[parked,window,floor,rail,fence,wood,foliage,lit,/D10 (lin stone|pearl|porcelain|lin grey)/.test(name)].map(Number).join('')
    mat.onBeforeCompile=function(shader,renderer){
      original.call(this,shader,renderer)
      Object.assign(shader.uniforms,{eSky:skyMix,eFlash:flash,eLamp:pool,eBulb:near,eTime:seconds,
        eHour:hour,eWater:water,eHit:hits,eFinish:{value:isMarking(name)?.62:1}})
      shader.vertexShader='varying vec3 ePosition;\n'+shader.vertexShader.replace('#include <project_vertex>',`
        #include <project_vertex>
        vec4 ep=vec4(transformed,1.);
        #ifdef USE_INSTANCING
          ep=instanceMatrix*ep;
        #endif
        ePosition=(modelMatrix*ep).xyz;
      `)
      let body=common
      if(wood||fence||rail)body+=`
        float landing=1.-smoothstep(1.5,11.6,length((ePosition.xz-vec2(-542.,310.))*vec2(.73,1.)));
        outgoingLight+=warmE*landing*vec3(.74,.458,.26)*(diffuseColor.rgb*.82+.014);
      `
      if(floor){
        Object.assign(shader.uniforms,roadMirror)
        shader.fragmentShader='uniform sampler2D eWetImage; uniform mat4 eWetMatrix; uniform float eWetLevel;\n'+shader.fragmentShader
        body+=ground
      }
      if(/D10 (lin stone|pearl|porcelain|lin grey)/.test(name))body+=facadeWash
      if(window)body+=glass
      if(parked)body+=`
        // Preserve sight-dependent probe reflections but do not create a self-lit cabin.
        // A Fresnel sky contribution remains when the lite build omits local probes.
        vec3 autoRay=reflect(-eyeDir,evNormal);
        float autoRim=.045+.955*pow(1.-facingE,5.);
        float skyFraction=smoothstep(-.22,.36,autoRay.y);
        vec3 skyRadiance=mix(vec3(.25,.36,.48),vec3(.034,.062,.115),eSky.x);
        skyRadiance=mix(skyRadiance,vec3(.35,.22,.14),eSky.y*.55);
        outgoingLight*=mix(.76,.34,eSky.x);
        outgoingLight+=skyRadiance*autoRim*mix(.18,1.,skyFraction)*(1.-.38*eSky.w);
      `
      if(wood)body+=`
        float ribE=vMapUv.y*114.;
        float grainE=1.-.22*(1.-smoothstep(.07,.29,abs(fract(ribE)-.5)))*(1.-smoothstep(.18,.52,fwidth(ribE)));
        outgoingLight*=vec3(.88,.793,.79)*grainE;
      `
      if(rail)body+=`
        float rimE=pow(1.-facingE,2.9);
        outgoingLight+=mix(vec3(.245,.338,.405),vec3(.016,.048,.098),eSky.x)*(.44+2.*rimE);
        diffuseColor.a=.172+.501*rimE;
      `
      if(fence)body+=`outgoingLight+=vec3(.262,.25,.233)*(.38+abs(evNormal.y))*(1.-eSky.x*.84);`
      if(foliage)body+=`outgoingLight*=1.-.625*eSky.x;`
      if(lit)body+=`outgoingLight+=lampCol*warmE*.86;`
      shader.fragmentShader=prefix+'\n'+shader.fragmentShader.replace('#include <opaque_fragment>',body+'\n#include <opaque_fragment>')
    }
  }
}

export function lanterns(scene:T.Scene){
  const geometry=new T.InstancedBufferGeometry()
  const quad=new T.PlaneGeometry(1,1)
  geometry.setIndex(quad.index)
  for(const name of ['position','uv'])geometry.setAttribute(name,quad.getAttribute(name))
  geometry.setAttribute('locationE',new T.InstancedBufferAttribute(new Float32Array(lamps.flatMap(({p})=>p.toArray())),3))
  geometry.setAttribute('kindE',new T.InstancedBufferAttribute(new Float32Array(lamps.map(l=>l.kind)),1))
  geometry.instanceCount=lamps.length
  const glow=new T.Mesh(geometry,new T.ShaderMaterial({
    transparent:true,depthWrite:false,blending:T.AdditiveBlending,
    uniforms:{eSky:skyMix},
    vertexShader:`
      attribute vec3 locationE;attribute float kindE;
      varying vec2 rim;varying float fade;varying float coreFade;varying vec3 glowTint;
      void main(){
        vec4 v=viewMatrix*vec4(locationE,1.);
        rim=uv-.5;
        float r=kindE<1.5?4.15:2.21;
        float rangeE=length(locationE-cameraPosition);
        fade=1.-smoothstep(120.,286.,rangeE);
        coreFade=1.-smoothstep(186.,350.,rangeE);
        v.xy+=position.xy*r;
        v.z+=.14;
        v.y-=.11;
        glowTint=kindE<.5||kindE>1.5?vec3(1.,.646,.323):vec3(1.,.813,.577);
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader:`
      uniform vec4 eSky;
      varying vec2 rim;varying float fade;varying float coreFade;varying vec3 glowTint;
      void main(){
        float d=length(rim);
        float halos=exp(-11.*d)*.568+exp(-5.6*d)*.098;
        float core=1.-smoothstep(.018,.063,length(rim*vec2(.94,1.86)));
        float rays=exp(-67.*min(abs(rim.x),abs(rim.y)))*exp(-8.*d)*.163;
        float light=((halos+rays)*fade+core*1.84*coreFade)*(1.-smoothstep(.39,.5,d));
        gl_FragColor=vec4(glowTint*light*max(eSky.x,eSky.y*.57)*(1.+eSky.z*.3),1.);
      }`
  }))
  glow.frustumCulled=false
  glow.layers.enable(MIRROR)
  glow.renderOrder=7
  scene.add(glow)
  // Two nearby sources provide moving parallax on metal, wet roads and an umbrella.
  const local=[new T.PointLight(0xffc482,0,16,2),new T.PointLight(0xffc482,0,16,2)]
  for(const l of local){l.layers.enable(MIRROR);scene.add(l)}
  const pair=new LampPair()
  let last=seconds.value
  return (camera:T.Camera)=>{
    if(!driven)water.value.setScalar(skyMix.value.z) // Legacy weather callers.
    const power=Math.max(skyMix.value.x,.57*skyMix.value.y)
    const dt=seconds.value-last
    last=seconds.value
    glow.visible=power>.001
    if(!glow.visible){
      for(let i=0;i<2;i++){local[i].intensity=0;near.value[i].w=0}
      return
    }
    const slots=pair.select(lamps,camera.position,dt)
    for(let i=0;i<2;i++){
      const point=local[i],bulb=near.value[i],{id,weight}=slots[i]
      point.userData.lampId=id
      if(id<0){point.intensity=0;bulb.w=0;continue}
      const light=lamps[id]
      point.position.copy(light.p)
      point.position.y-=.16
      bulb.set(point.position.x,point.position.y,point.position.z,weight)
      point.color.setHex(light.kind===1?0xffd098:0xffc482)
      point.intensity=power*[17.3,42.6,5.72,9.4][light.kind]*weight
      point.distance=[12,19,8,9][light.kind]
    }
  }
}
