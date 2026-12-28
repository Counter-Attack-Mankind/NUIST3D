import * as T from 'three'
import heads from './lamps.json'
import {MIRROR} from '../lod/grove'

// Fixed lamp positions come from the actual mesh inventory in Blender metres.
// Map the diffuse pools once, leaving local specular accents to the nearest fixtures.
const W=2304,H=1536
const lamps=heads.map(([x,y,z,kind])=>({p:new T.Vector3(x,z,-y),kind}))
const field=new Uint8Array(W*H)
for(const {p,kind} of lamps){
  const radius=[13.4,21,7.3,7.7][kind]
  const a=p.x+W/2,b=p.z+H/2
  for(let y=Math.max(0,Math.floor(b-radius));y<=Math.min(H-1,b+radius);y++)
    for(let x=Math.max(0,Math.floor(a-radius));x<=Math.min(W-1,a+radius);x++){
      const r=((x+.5-a)**2+(y+.5-b)**2)/(radius*radius)
      if(r>=1)continue
      const light=(1-r)**2/(1+6.2*r)
      field[x+y*W]=Math.min(255,field[x+y*W]+Math.round(light*234))
    }
}
const map=new T.DataTexture(field,W,H,T.RedFormat)
map.magFilter=map.minFilter=T.LinearFilter
map.needsUpdate=true
export const skyMix={value:new T.Vector4(0,0,0,0)} // night, sunset, rain, cloud
export const flash={value:0}
export const pool={value:map}
export const seconds={value:0}
const near={value:[new T.Vector3(),new T.Vector3()]}
const prefix=`
 uniform vec4 eSky;
 uniform float eFlash;
 uniform float eTime;
 uniform vec3 eBulb[2];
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
 float lampE=texture2D(eLamp,ePosition.xz/vec2(2304.,1536.)+.5).r;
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
 if(eSky.z>.002 && evNormal.y>.52){
   vec2 drift=ePosition.xz;
   vec2 low=drift*.341,fr=fract(low);
   fr=fr*fr*(3.-2.*fr);
   float streak=mix(mix(haloHash(floor(low)),haloHash(floor(low)+vec2(1,0)),fr.x),
     mix(haloHash(floor(low)+vec2(0,1)),haloHash(floor(low)+vec2(1)),fr.x),fr.y);
   float waterFilm=smoothstep(.32,.89,streak+.08*sin(dot(drift,vec2(2.37,.88))));
   float shine=pow(1.-facingE,3.)*(.34+.66*waterFilm);
   vec3 wetSky=mix(vec3(.25,.32,.43),vec3(.026,.051,.106),eSky.x);
   float wetDistance=length(cameraPosition-ePosition);
   float rippleE=0.;
   if(wetDistance<16.){
      vec2 cells=drift*3.6;
      float seedE=haloHash(floor(cells));
      vec2 centerE=.5+.28*(vec2(seedE,fract(47.71*seedE))-.5);
      float radiusE=distance(fract(cells),centerE);
      float lifeE=fract(eTime*1.342+seedE*17.);
      float ringE=abs(radiusE-lifeE*.355);
      rippleE=(1.-smoothstep(.005,.038,ringE))*(1.-lifeE)*(1.-smoothstep(5.,16.,wetDistance));
   }
   vec3 specularE=vec3(0.);
   for(int i=0;i<2;i++){
     vec3 d=eBulb[i]-ePosition;
     float highlight=max(dot(normalize(d),reflect(-eyeDir,evNormal)),.0);
     specularE+=lampCol*pow(highlight,25.+waterFilm*34.)*54./(9.+dot(d,d));
   }
   float wet=eSky.z*smoothstep(.47,.98,evNormal.y);
   outgoingLight=mix(outgoingLight,outgoingLight*(.71-.24*waterFilm)+(shine+rippleE*.3)*wetSky+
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
 outgoingLight+=interior*shadeE*blind*warmE*(.14+choice*choice*.493);
`
export function localLight(materials:Set<T.MeshStandardMaterial>){
  for(const mat of materials){
    const name=mat.name
    if(name==='Water')continue
    const window=/glass|窗扇|门玻璃|阅览厅玻璃|\bpane\d?\b|^V night|^D10 (lin slate|smoke|blue|shade|aqua|frost|met glass|teal|lan green|reef)/i.test(name)
      &&!/^E12 |roofglass|green glass/i.test(name)
    const floor=/Asphalt|Tarmac|Repair|pavement|concrete_path|paving|VWalk|chalk|Road_Marking|yellow|木|timber|红色慢行道|路面|kerbstone|石板|tile|walk|^P8 aggregate/i.test(name)
    const rail=name==='E12 gallery glass'
    const fence=name==='E12 brushed steel'
    const wood=name==='E12 bank timber'
    const foliage=/leaves|leaf|柳叶|柳梢|bark|needles|leaflet|扇叶|blossom/.test(name)
    const lit=/tunnel lamp|灯罩/.test(name)
    if(!window&&!floor&&!rail&&!fence&&!foliage&&!lit&&!/wall|stone|granite|ivory|plaster|漆|墙|VPaint|VBlock|enamel|Grass|草|silver|satin|pearl|porcelain|lin grey/i.test(name))continue
    if(rail){mat.side=T.DoubleSide;mat.depthWrite=false;mat.forceSinglePass=true}
    if(wood&&mat.map)mat.map.anisotropy=6
    const original=mat.onBeforeCompile
    const key=mat.customProgramCacheKey()
    mat.customProgramCacheKey=()=>key+'-evening-'+[window,floor,rail,fence,wood,foliage,lit,/D10 (lin stone|pearl|porcelain|lin grey)/.test(name)].map(Number).join('')
    mat.onBeforeCompile=function(shader,renderer){
      original.call(this,shader,renderer)
      Object.assign(shader.uniforms,{eSky:skyMix,eFlash:flash,eLamp:pool,eBulb:near,eTime:seconds})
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
      if(floor)body+=ground
      if(/D10 (lin stone|pearl|porcelain|lin grey)/.test(name))body+=facadeWash
      if(window)body+=glass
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
      varying vec2 rim;varying float fade;varying vec3 glowTint;
      void main(){
        vec4 v=viewMatrix*vec4(locationE,1.);
        rim=uv-.5;
        float r=kindE<1.5?4.15:2.21;
        fade=1.-smoothstep(98.,286.,-v.z);
        v.xy+=position.xy*r;
        v.z+=.14;
        v.y-=.11;
        glowTint=kindE<.5||kindE>1.5?vec3(1.,.646,.323):vec3(1.,.813,.577);
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader:`
      uniform vec4 eSky;
      varying vec2 rim;varying float fade;varying vec3 glowTint;
      void main(){
        float d=length(rim);
        float halos=exp(-11.*d)*.568+exp(-5.6*d)*.098;
        float core=1.-smoothstep(.018,.063,length(rim*vec2(.94,1.86)));
        float rays=exp(-67.*min(abs(rim.x),abs(rim.y)))*exp(-8.*d)*.163;
        float light=(halos+rays+core*1.84)*(1.-smoothstep(.39,.5,d));
        gl_FragColor=vec4(glowTint*light*fade*max(eSky.x,eSky.y*.48)*(1.+eSky.z*.3),1.);
      }`
  }))
  glow.frustumCulled=false
  glow.layers.enable(MIRROR)
  glow.renderOrder=7
  scene.add(glow)
  // Two nearby sources provide moving parallax on metal, wet roads and an umbrella.
  const local=[new T.PointLight(0xffc482,0,16,2),new T.PointLight(0xffd098,0,16,2)]
  for(const l of local){l.layers.enable(MIRROR);scene.add(l)}
  return (camera:T.Camera)=>{
    const power=Math.max(skyMix.value.x,.57*skyMix.value.y)
    glow.visible=power>.01
    if(!glow.visible){for(const l of local)l.intensity=0;return}
    let a=0,b=1,one=Infinity,two=Infinity
    for(let i=0;i<lamps.length;i++){
      const d=lamps[i].p.distanceToSquared(camera.position)
      if(d<one){two=one;b=a;one=d;a=i}
      else if(d<two){two=d;b=i}
    }
    for(const [i,index] of [a,b].entries()){
      const light=lamps[index],point=local[i]
      point.position.copy(light.p)
      point.position.y-=.16
      near.value[i].copy(point.position)
      point.intensity=power*[17.3,42.6,5.72,9.4][light.kind]*
        (1-T.MathUtils.smoothstep(Math.sqrt(i===0?one:two),11,22))
      point.distance=[12,19,8,9][light.kind]
    }
  }
}
