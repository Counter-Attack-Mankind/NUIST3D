import * as T from 'three'
import type {Sky} from 'three/addons/objects/Sky.js'
import type {World} from '../world'
import {lanterns,skyMix,flash,seconds} from './light'
import {clearMirror} from '../water'

import {Climate,randomStream} from '../weather/simulation'
import {localRain,rainHeights} from '../weather/drops'
export {conditions,type Weather} from '../weather/simulation'

const parameter=new URLSearchParams(location.search)
const overcast=parameter.get('sky')==='cloud'||(parameter.has('video')&&!parameter.has('sky'))
const mix=T.MathUtils.lerp,smooth=T.MathUtils.smoothstep
export const climate=Object.assign(new Climate(parameter),{
  impacts:Array.from({length:8},()=>new T.Vector4(0,0,1,0))
})

// Layer the sunset, atmospheric haze and night dome over three.js's integrated daytime sky.
function skyDome(sky:Sky){
  const m=sky.material
  Object.assign(m.uniforms,{eSky:skyMix,eFlash:flash})
  m.fragmentShader='uniform vec4 eSky;uniform float eFlash;\n'+m.fragmentShader.replace('#include <tonemapping_fragment>',`
    float tall=smoothstep(-.03,.73,direction.y);
    float halo=max(dot(direction,normalize(vec3(vSunDirection.x,.047,vSunDirection.z))),0.);
    vec3 horizonE=vec3(.968,.361,.177)+.16*vec3(.25,.44,.71);
    vec3 evening=mix(horizonE,vec3(.098,.077,.244),pow(tall,.47));
    float beam=pow(halo,17.);
    vec3 solar=vec3(1.86,.746,.238)*(beam*.48+pow(halo,380.)*.862);
    vec2 qE=direction.xz/max(.07,direction.y+.164)*vec2(2.89,5.8)+time*.014;
    float stratusE=.55*vnoise(qE)+.248*vnoise(qE*2.66)+.133*vnoise(qE*5.2)+.074*vnoise(qE*9.86);
    // Three's vnoise returns signed values. Keep every channel nonnegative before ACES.
    stratusE=clamp(.5+.523*stratusE,.0,1.);
    float veil=smoothstep(.429,.783,stratusE)*smoothstep(.002,.31,direction.y);
    evening+=vec3(.614,.371,.279)*veil*(.36+.92*beam);
    evening=mix(evening,vec3(.304,.199,.331),.49*smoothstep(.60,.87,stratusE));
    float discE=1.-smoothstep(.007,.009,length(direction-normalize(vec3(vSunDirection.x,.047,vSunDirection.z))));
    evening+=solar+vec3(4.,2.87,1.33)*discE;
    vec3 plain=max(gl_FragColor.rgb,vec3(0.));
    plain=mix(plain,evening,eSky.y);
    vec3 moonDir=normalize(vec3(.32,.397,-.817));
    float moonDist=length(direction-moonDir);
    vec3 lunar=vec3(.211,.306,.614)*exp(-8.4*moonDist)+vec3(1.75,1.887,2.2)*(1.-smoothstep(.013,.014,moonDist));
    vec2 st=direction.xz*272./(.34+max(.0,direction.y));
    vec3 rnd=fract(floor(st).xyx*.1031);
    rnd+=dot(rnd,rnd.yzx+33.33);
    float star=smoothstep(.997,1.,fract((rnd.x+rnd.y)*rnd.z))*(1.-smoothstep(.0,.235,length(fract(st)-.5)));
    vec3 navy=mix(vec3(.082,.104,.177),vec3(.009,.016,.057),pow(tall,.38));
    navy+=vec3(.047,.047,.047)*veil+(lunar+vec3(star)*smoothstep(.04,.4,direction.y))*(1.-.85*veil);
    plain=mix(plain,navy,eSky.x);
    vec3 sheetE=mix(vec3(.459,.541,.644),vec3(.157,.194,.236)+vec3(.424,.416,.415)*stratusE,smoothstep(-.04,.37,direction.y));
    sheetE*=mix(vec3(1.),vec3(1.,.816,.773),eSky.y);
    sheetE*=mix(vec3(1.),vec3(.083,.108,.17),eSky.x);
    plain=mix(plain,sheetE,eSky.w);
    gl_FragColor.rgb=plain+vec3(.785,.871,1.23)*eFlash*(.47+stratusE);
    #include <tonemapping_fragment>
  `)
}
function shower(scene:T.Scene){
  const g=new T.BufferGeometry()
  const rnd=randomStream(climate.seed^0xa95f)
  const heights=rainHeights()
  const count=4740
  const a=new Float32Array(count*6),b=new Float32Array(count*2)
  for(let i=0;i<count;i++){
    const p=[rnd()*28-14,rnd()*16-8,rnd()*28-14]
    a.set([...p,...p],i*6);b[i*2+1]=1
  }
  g.setAttribute('position',new T.BufferAttribute(a,3))
  g.setAttribute('tail',new T.BufferAttribute(b,1))
  const uniforms={sky:skyMix,base:{value:0},wind:{value:0},guard:{value:0},
    roof:{value:heights.texture},drift:{value:new T.Vector3()}}
  const rain=new T.LineSegments(g,new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms,
    vertexShader:`
      uniform float base,wind,guard;
      uniform vec4 sky;
      uniform sampler2D roof;
      uniform vec3 drift;
      attribute float tail;
      varying float opacity;
      void main(){
        vec3 volume=vec3(28.,16.,28.);
        float speed=10.62+fract(position.x*7.6)*5.8;
        vec3 direction=vec3(.119+wind*.22,-1.,.03);
        vec3 p=position+drift*speed;
        p=mod(p-cameraPosition+volume*.5,volume)-volume*.5;
        p+=tail*(.11+.07*wind)*direction;
        float nearFade=smoothstep(.41,1.67,length(p));
        float umbrella=mix(1.,smoothstep(.42,.86,length(p.xz)),guard);
        opacity=nearFade*umbrella*(1.-.75*tail)*(1.-smoothstep(6.,14.,length(p)))*(.39-.14*sky.x)*smoothstep(.0,.17,sky.z);
        vec2 cell=floor((p.xz+cameraPosition.xz)*.5);
        vec2 local=cell-floor(cameraPosition.xz*.5);
        p+=cameraPosition;
        if(all(greaterThanEqual(local,vec2(-4.)))&&all(lessThan(local,vec2(4.)))){
          float top=texture2D(roof,(mod(cell,8.)+.5)/8.).r;
          opacity*=smoothstep(-.04,.21,p.y-top);
        }
        opacity*=smoothstep(-.16,.167,p.y-base);
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`varying float opacity;
      void main(){gl_FragColor=vec4(.809,.89,.99,opacity);}`
  }))
  rain.frustumCulled=false
  rain.renderOrder=9
  scene.add(rain)
  return {rain,uniforms,heights}
}

function lightning(scene:T.Scene){
  const points:T.Vector3[]=[]
  function branch(base:T.Vector3,n:number,dx:number,drift:number){
    let p=base
    for(let i=0;i<n;i++){
      const a=Math.sin((p.y+i)*24.114)*drift
      const v=new T.Vector3(p.x+dx+a,p.y-6,p.z+Math.cos(i*2.34)*4.)
      points.push(p,v)
      if(n>17 && i%8===4)branch(v,7+i%5,5*Math.sign(a),3.8)
      p=v
    }
  }
  branch(new T.Vector3(0,380,0),59,-.94,8)
  const bolt=new T.LineSegments(new T.BufferGeometry().setFromPoints(points),
    new T.LineBasicMaterial({color:0xd2e3ff,fog:false,transparent:true,depthWrite:false,blending:T.AdditiveBlending}))
  scene.add(bolt)
  return bolt
}
export function weather(scene:T.Scene,sky:Sky,sun:T.DirectionalLight,hemi:T.HemisphereLight,
    sunVector:T.Vector3,renderer:T.WebGLRenderer){
  const dome=sky.material.uniforms
  const morning=new T.Color(),skyColor=new T.Color(),land=new T.Color(),fogDay=new T.Color()
  const original=sunVector.clone(),sunTint=sun.color.clone(),strength=sun.intensity
  const originalHemi=hemi.color.clone(),ground=hemi.groundColor.clone()
  const baseTime=overcast?2.04:1.5
  const updateLights=lanterns(scene)
  skyDome(sky)
  const {rain,uniforms,heights}=shower(scene),bolt=lightning(scene)
  const impacts=localRain(scene,climate.impacts,randomStream(climate.seed^0xc4d2))
  const lastCheck=new T.Vector3(1e6,0,0)
  const shade=new T.Vector3(0,1,0)
  const noFlash=matchMedia('(prefers-reduced-motion: reduce)').matches||parameter.has('noflash')
  const fog=scene.fog as T.FogExp2
  let previous='',strikeId=0,check=0,skyTime=0
  const ahead=new T.Vector3()
  function before(camera:T.PerspectiveCamera,dt:number,world:World,detail:number,under:number,umbrella:number|boolean=false){
    if(document.hidden||!Number.isFinite(dt)||dt<0)dt=0
    seconds.value+=dt
    climate.advance(dt)
    const {hour:h,wet,storm,rainRate,wind,cloud:blend,strike}=climate
    const night=1-smooth(h,4.8,6.31)+smooth(h,18.59,19.88)
    const dawn=1-smooth(Math.abs(h-6.148),.16,1.64)
    const sunset=Math.max(dawn,1-smooth(Math.abs(h-18.48),.12,2.26))
    climate.night=night;climate.glow=sunset
    const key=Math.round(h*20)+'/'+Math.round(blend*16)+'/'+Math.round(rainRate*8)
    const changed=previous!==key
    if(changed){previous=key;clearMirror()}
    if(wet){
      if(check<=0||lastCheck.distanceToSquared(camera.position)>.16){
        const from=camera.position.clone()
        // Protect the path below the inclined street and all modelled awnings.
        climate.cover=world.occluded(from,shade,18)
        const base=world.ground(from.x,from.z,from.y)
        uniforms.base.value=Number.isFinite(base)?base:-200
        lastCheck.copy(from);check=.319
      }
      check-=dt
    }else{climate.cover=false;check=0}
    skyMix.value.set(night,sunset,rainRate,blend)
    rain.visible=wet&&!climate.cover&&under<=0
    climate.drops=rain.visible?rainRate:0
    const guard=T.MathUtils.clamp(Number(umbrella),0,1)
    if(rain.visible){
      heights.update(camera.position,world)
      rain.geometry.setDrawRange(0,2*Math.round((detail<1?1260:4740)*rainRate))
      uniforms.wind.value=wind
      uniforms.guard.value=guard
      const d=uniforms.drift.value
      d.x+=(.119+.22*wind)*dt;d.y-=dt;d.z+=.03*dt
    }
    impacts(dt,camera.position,world,climate.drops,wind,guard)
    if(strikeId!==strike.id){
      strikeId=strike.id
      camera.getWorldDirection(ahead)
      ahead.y=0
      ahead.normalize().applyAxisAngle(shade,strike.angle)
      bolt.position.copy(camera.position).addScaledVector(ahead,540)
      bolt.position.y=3
      bolt.rotation.y=strike.rotation
    }
    const lite=noFlash?0:Math.pow(strike.remaining/.72,3)*.74
    flash.value=lite
    bolt.visible=!noFlash&&lite>.045
    bolt.material.opacity=lite
    // Keep the original afternoon direction for the reference-camera checks.
    const sunMove=smooth(Math.abs(h-13),.02,2.9)
    sunVector.set(176*Math.cos(Math.PI*T.MathUtils.clamp((h-6)/14,0,1)),Math.max(7.6,180*Math.cos((h-12)*.241)),48)
      .lerp(original,1-sunMove).lerp(ahead.set(72,101,-157),night)
    dome.sunPosition.value.copy(sunVector)
    skyTime+=dt*(.47+2.93*storm)
    dome.time.value=skyTime
    sun.color.copy(sunTint).lerp(morning.setHex(0xff983e),sunset).lerp(morning.setHex(0xa3bdff),night)
      .lerp(morning.setHex(0xe9f1ff),blend*.46)
    sun.intensity=mix(mix(strength,1.78,sunset),.184,night)*(1-blend*.84)+lite*2.9
    hemi.color.copy(originalHemi).lerp(skyColor.setHex(0xf5c1b7),sunset)
      .lerp(skyColor.setHex(0x849ad6),night).lerp(skyColor.setHex(0xdce7ff),lite*.8)
    hemi.groundColor.copy(ground).lerp(land.setHex(0xb36f5f),sunset).lerp(land.setHex(0x504963),night)
    hemi.intensity=mix(mix(baseTime,1.08,sunset)+blend*.153,.396,night)*(1-.16*rainRate-.12*storm)+lite*1.8
    renderer.toneMappingExposure=.83+.056*sunset+.156*night
    scene.environmentIntensity=mix(.035,.004,night)
    if(under>0){fog.color.setHex(0x145052);fog.density=.13+.035*under}
    else{
      fog.color.setHex(0xd1e2eb).lerp(fogDay.setHex(0xffb699),sunset)
        .lerp(fogDay.setHex(0xb6c3ce),blend).lerp(fogDay.setHex(0x738394),storm)
        .lerp(fogDay.setHex(0x1d2d50),night).lerp(fogDay.setHex(0xacbad8),lite)
      fog.density=.00135+sunset*.00082+night*.00158+climate.fog
    }
    updateLights(camera)
    return changed
  }
  return before
}
