import * as T from 'three'
import type {Sky} from 'three/addons/objects/Sky.js'
import type {World} from '../world'
import {lanterns,skyMix,flash,seconds} from './light'
import {clearMirror} from '../water'

export const conditions={sun:'晴天',cloud:'多云',rain:'下雨',storm:'雷暴'}
export type Weather=keyof typeof conditions
const phases={dawn:6,day:13,dusk:18.5,night:21}
const parameter=new URLSearchParams(location.search)
const phase=parameter.get('time')??'day'
let initial=Object.hasOwn(phases,phase)?phases[phase as keyof typeof phases]:Number(phase)
if(!Number.isFinite(initial)||initial<0||initial>=24)initial=13
const arg=parameter.get('weather')||parameter.get('sky')||''
const overcast=parameter.get('sky')==='cloud'||(parameter.has('video')&&!parameter.has('sky'))
const mix=T.MathUtils.lerp,smooth=T.MathUtils.smoothstep
export const climate={
  hour:initial,
  weather:(Object.hasOwn(conditions,arg)?arg:overcast?'cloud':'sun') as Weather,
  cover:false,thunder:0,drops:0,night:0,glow:0,animate:false,
  get wet(){return this.weather==='rain'||this.weather==='storm'},
  get time(){const mins=Math.round(this.hour*60)%1440;return String(Math.floor(mins/60)).padStart(2,'0')+':'+String(mins%60).padStart(2,'0')}
}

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
  let seed=18871
  function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
  const count=4740
  const a=new Float32Array(count*6),b=new Float32Array(count*2)
  for(let i=0;i<count;i++){
    const p=[rnd()*28-14,rnd()*16-8,rnd()*28-14]
    a.set([...p,...p],i*6);b[i*2+1]=1
  }
  g.setAttribute('position',new T.BufferAttribute(a,3))
  g.setAttribute('tail',new T.BufferAttribute(b,1))
  const uniforms={clock:seconds,sky:skyMix,base:{value:0},wind:{value:0},guard:{value:0}}
  const rain=new T.LineSegments(g,new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms,
    vertexShader:`
      uniform float clock,base,wind,guard;
      uniform vec4 sky;
      attribute float tail;
      varying float opacity;
      void main(){
        vec3 volume=vec3(28.,16.,28.);
        float speed=10.62+fract(position.x*7.6)*5.8+wind*4.;
        vec3 direction=vec3(.119+wind*.22,-1.,.03);
        vec3 p=position+direction*clock*speed;
        p=mod(p-cameraPosition+volume*.5,volume)-volume*.5;
        p+=tail*(.149+.117*wind)*direction;
        float nearFade=smoothstep(.41,1.67,length(p));
        float umbrella=mix(1.,smoothstep(.42,.86,length(p.xz)),guard);
        opacity=nearFade*umbrella*(1.-.75*tail)*(1.-smoothstep(6.,14.,length(p)))*(.44-.167*sky.x);
        p+=cameraPosition;
        opacity*=smoothstep(-.16,.167,p.y-base);
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`varying float opacity;
      void main(){gl_FragColor=vec4(.809,.89,.99,opacity);}`
  }))
  rain.frustumCulled=false
  rain.renderOrder=9
  scene.add(rain)
  return {rain,uniforms}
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
  const {rain,uniforms}=shower(scene),bolt=lightning(scene)
  const lastCheck=new T.Vector3(1e6,0,0)
  const shade=new T.Vector3(0,1,0)
  const noFlash=matchMedia('(prefers-reduced-motion: reduce)').matches||parameter.has('noflash')
  const fog=scene.fog as T.FogExp2
  let previous='',delay=3.4,strike=0,boom=0,check=0
  const ahead=new T.Vector3()
  function before(camera:T.PerspectiveCamera,dt:number,world:World,detail:number,under:number,umbrella:boolean){
    seconds.value+=dt
    if(climate.animate)climate.hour=(climate.hour+dt*.044)%24
    const h=climate.hour,w=climate.weather
    const wet=climate.wet,storm=w==='storm'
    const night=1-smooth(h,4.8,6.31)+smooth(h,18.59,19.88)
    const dawn=1-smooth(Math.abs(h-6.148),.16,1.64)
    const sunset=Math.max(dawn,1-smooth(Math.abs(h-18.48),.12,2.26))
    const blend=storm?1:w==='rain'?.954:w==='cloud'?.747:0
    climate.night=night;climate.glow=sunset
    const key=Math.round(h*20)+w
    const changed=previous!==key
    if(changed){previous=key;clearMirror()}
    if(wet){
      if(check<=0||lastCheck.distanceToSquared(camera.position)>1){
        const from=camera.position.clone()
        // Protect the path below the inclined street and all modelled awnings.
        climate.cover=world.occluded(from,shade,18)
        uniforms.base.value=world.ground(from.x,from.z,from.y)
        lastCheck.copy(from);check=.319
      }
      check-=dt
    }else{climate.cover=false;check=0}
    let lite=0
    const wetness=storm?1:wet?.81:0
    skyMix.value.set(night,sunset,wetness,blend)
    rain.visible=wet&&!climate.cover&&under<=0
    climate.drops=rain.visible?wetness:0
    rain.geometry.setDrawRange(0,detail<1?2520:storm?9480:6470)
    uniforms.wind.value=storm?1:.2
    uniforms.guard.value=umbrella?1:0
    if(storm){
      delay-=dt
      if(delay<=0){
        delay=8.15+Math.random()*14.16
        strike=.72
        camera.getWorldDirection(ahead)
        ahead.y=0
        ahead.normalize().applyAxisAngle(shade,Math.random()*.88-.44)
        bolt.position.copy(camera.position).addScaledVector(ahead,540)
        bolt.position.y=3
        bolt.rotation.y=Math.random()*.67
        boom=1.24+Math.random()*1.7
      }
      if(boom>0){boom-=dt;if(boom<=0)climate.thunder++}
      if(strike>0){
        strike-=dt
        lite=Math.pow(Math.max(0,strike/.72),3)*(noFlash?.07:.74)
      }
    }else{strike=boom=0;delay=3.4}
    flash.value=lite
    bolt.visible=!noFlash&&lite>.045
    bolt.material.opacity=lite
    // Keep the original afternoon direction for the reference-camera checks.
    const sunMove=smooth(Math.abs(h-13),.02,2.9)
    sunVector.set(176*Math.cos(Math.PI*T.MathUtils.clamp((h-6)/14,0,1)),Math.max(7.6,180*Math.cos((h-12)*.241)),48)
      .lerp(original,1-sunMove).lerp(ahead.set(72,101,-157),night)
    dome.sunPosition.value.copy(sunVector)
    dome.time.value=seconds.value*(storm?3.4:.47)
    sun.color.copy(sunTint).lerp(morning.setHex(0xff983e),sunset).lerp(morning.setHex(0xa3bdff),night)
      .lerp(morning.setHex(0xe9f1ff),blend*.46)
    sun.intensity=mix(mix(strength,1.78,sunset),.184,night)*(1-blend*.84)+lite*2.9
    hemi.color.copy(originalHemi).lerp(skyColor.setHex(0xf5c1b7),sunset)
      .lerp(skyColor.setHex(0x849ad6),night).lerp(skyColor.setHex(0xdce7ff),lite*.8)
    hemi.groundColor.copy(ground).lerp(land.setHex(0xb36f5f),sunset).lerp(land.setHex(0x504963),night)
    hemi.intensity=mix(mix(baseTime,1.08,sunset)+blend*.153,.396,night)*(storm?.72:wet?.884:1)+lite*1.8
    renderer.toneMappingExposure=.83+.056*sunset+.156*night
    scene.environmentIntensity=mix(.035,.004,night)
    if(under>0){fog.color.setHex(0x145052);fog.density=.13+.035*under}
    else{
      fog.color.setHex(0xd1e2eb).lerp(fogDay.setHex(0xffb699),sunset)
        .lerp(fogDay.setHex(storm?0x738394:0xb6c3ce),blend)
        .lerp(fogDay.setHex(0x1d2d50),night).lerp(fogDay.setHex(0xacbad8),lite)
      fog.density=.00135+sunset*.00082+night*.00158+(storm?.00526:wet?.00296:blend*.00058)
    }
    updateLights(camera)
    return changed
  }
  return before
}
