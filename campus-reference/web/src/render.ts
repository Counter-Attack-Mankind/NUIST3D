import type {Explorer} from './explore/walk'
import {Daylight} from './renderperf/light'
import {RenderBudget} from './renderperf/budget'
import {prepareEnvironment} from './renderperf/environment'
import {setSurface} from './explore/light'
import {climate as skySettings,weather} from './explore/weather'
import {MIRROR,SHADOW} from './lod/grove'
import type {createLod} from './lod'
import {grass} from './grass'
import * as T from 'three'
import {Sky} from 'three/addons/objects/Sky.js'
import {cfg,Flight} from './flight'
import {waterTime,reflect,clearMirror} from './water'

export function graphics(){
  const params=new URLSearchParams(location.search)
  const overcast=params.get('sky')==='cloud'||(params.has('video')&&!params.has('sky'))
  const renderer=new T.WebGLRenderer({antialias:true})
  document.body.prepend(renderer.domElement)
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=.83
  renderer.shadowMap.type=T.PCFShadowMap
  const scene=new T.Scene()
  const camera=new T.PerspectiveCamera(params.has('video')?84:cfg.fov,1,cfg.near,cfg.far)
  const sun=new T.DirectionalLight(0xfff2db,2.05)
  // The westbound ride looks into the sun beyond the bridges. Keep a fixed
  // afternoon direction throughout that recording, including stops and U-turns.
  const ride=params.get('film')?.startsWith('w')&&!overcast&&params.get('sun')!=='default'
  const sunVector=ride?new T.Vector3(-164,86,-11):new T.Vector3(100,150,65)
  if(ride){sun.color.setHex(0xffedd3);sun.intensity=2.58}
  sun.castShadow=true
  sun.shadow.mapSize.setScalar(2048)
  sun.shadow.normalBias=.09
  Object.assign(sun.shadow.camera,{left:-85,right:85,top:85,bottom:-85,near:1,far:400})
  sun.shadow.camera.updateProjectionMatrix()
  if(overcast){sun.color.setHex(0xffffff);sun.intensity=.66}
  const hemi=new T.HemisphereLight(overcast?0xe9ecf2:0xdceeff,overcast?0xb6b5b2:0xc1ad97,overcast?2.04:1.5)
  scene.add(sun,sun.target,hemi)
  const sky=new Sky()
  sky.scale.setScalar(2500)
  const u=sky.material.uniforms
  u.sunPosition.value.copy(sunVector)
  u.mieCoefficient.value=.006;u.rayleigh.value=1.3
  if(ride){
    u.turbidity.value=2.65
    u.rayleigh.value=1.57
    u.mieCoefficient.value=.0041
    u.cloudCoverage.value=.336
    u.cloudDensity.value=.46
  }
  if(overcast){
    u.showSunDisc.value=false
    u.cloudCoverage.value=.86
    u.cloudDensity.value=.78
    sky.material.fragmentShader=sky.material.fragmentShader.replace('gl_FragColor = vec4( texColor, 1.0 );',`
      vec2 cloudPlane=direction.xz/max(.08,direction.y+.12);
      vec2 q=cloudPlane*3.5;
      float stratus=.5+.24*vnoise(q)+.135*vnoise(q*2.13)+.07*vnoise(q*4.38)+.04*vnoise(q*8.92)+.02*vnoise(q*18.7);
      float falloff=smoothstep(.02,.32,direction.y);
      vec3 sheet=mix(vec3(.68,.68,.74),vec3(.49,.51,.61)+stratus*.238,falloff);
      gl_FragColor=vec4(sheet+min(texColor.g,.85)*.069,1.);
    `)
  }
  if(!overcast&&params.get('daylight')!=='off'){
    // Expose the bright clear sky independently, retaining the procedural clouds
    // and the solar disc. This also determines the light used to prefilter glass.
    sky.material.fragmentShader=sky.material.fragmentShader.replace('gl_FragColor = vec4( texColor, 1.0 );',`
      float haze=1.-smoothstep(.03,.6,direction.y);
      float glare=pow(max(0.,cosTheta),375.);
      vec3 blue=vec3(.082,.213,.427);
      vec3 horizon=vec3(.405,.584,.81);
      vec3 air=mix(blue,horizon,haze*haze);
      vec3 clouds=max(vec3(0.),texColor-skyInscatter-L0*.04-sundiscColor);
      vec3 scatter=skyInscatter*vec3(.069,.11,.134);
      vec3 white=vec3(.95,.982,1.02)*min(2.2,dot(clouds,vec3(.2126,.7152,.0722))*.53);
      vec3 visible=air+scatter/(1.+2.*scatter)+white;
      float forwardLobe=pow(max(0.,cosTheta),21.);
      visible=mix(visible,vec3(.57,.85,1.23),.82*forwardLobe);
      visible+=vec3(.95,1.12,1.37)*glare+3.2*pow(glare,7.)+min(texColor,sundiscColor);
      gl_FragColor=vec4(visible,1.);
    `)
  }
  const budget=new RenderBudget()
  const lighting=new Daylight(params)
  function originalSky(){
    const pm=new T.PMREMGenerator(renderer)
    const env=new T.Scene()
    env.add(sky)
    const target=pm.fromScene(env,.02,1,3000)
    scene.environment=target.texture
    scene.environmentIntensity=.035
    pm.dispose()
    return {select:(_cloud:number)=>{},dispose:()=>target.dispose()}
  }
  const environment=params.get('probes')==='off'?originalSky():prepareEnvironment(renderer,scene,overcast)
  addEventListener('pagehide',event=>{if(!event.persisted)environment.dispose()},{once:false})
  scene.add(sky)
  scene.fog=new T.FogExp2(0xd1e2eb,.00135)
  sun.shadow.camera.layers.enable(SHADOW)
  scene.children.forEach(o=>o.layers.enable(MIRROR))
  const drone=new T.Group()
  scene.add(drone)
  const part=(x:number,y:number,z:number,w:number,h:number,d:number,color:number)=>{
    const mesh=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color}))
    mesh.position.set(x,y,z);mesh.castShadow=true;drone.add(mesh)
    return mesh
  }
  part(0,0,0,.23,.115,.36,0xe3e7ec)
  part(0,-.06,-.17,.12,.1,.1,0x152331)
  const rotors:T.Mesh[]=[]
  for(const i of [-1,1]){
    part(0,0,0,.73,.035,.04,0x253342).rotation.y=i*Math.PI/4
    for(const j of [-1,1]){
      part(i*.26,.025,j*.26,.07,.08,.07,j>0?0xf34729:0x202733)
      rotors.push(part(i*.26,.08,j*.26,.31,.01,.025,0x26323b))
    }
  }
  function resize(){
    camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
    renderer.setSize(innerWidth,innerHeight)
  }
  addEventListener('resize',resize)
  let ratio=1
  function applyBudget(){
    const next=ratio*budget.profile.scale
    if(renderer.getPixelRatio()!==next)renderer.setPixelRatio(next)
    clearMirror()
  }
  let detail=1
  let wasThird=false,lastPose=-Infinity,lastAngle=0,lastPlaying=false,lastUmbrella=false
  const anchor=new T.Vector3(Infinity,0,0)
  function quality(level:string){
    detail=Number(level)<1?.68:Number(level)>1?1.42:1
    const resolution=detail>1?3072:2048
    if(sun.shadow.mapSize.x!==resolution){
      sun.shadow.map?.dispose()
      sun.shadow.map=null
      sun.shadow.mapSize.setScalar(resolution)
    }
    clearMirror()
    anchor.setScalar(Infinity)
    renderer.shadowMap.autoUpdate=false
    sun.shadow.normalBias=detail>1?.045:.072
    ratio=Math.min(devicePixelRatio,Number(level))
    applyBudget()
    renderer.shadowMap.enabled=Number(level)>=1
    scene.traverse(o=>{if(o instanceof T.Mesh)o.material.needsUpdate=true})
    resize()
  }
  const wire=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x35ffbf,depthTest:false,transparent:true,opacity:.55}))
  const center=new T.Vector3(Infinity,0,0)
  wire.frustumCulled=false
  scene.add(wire)
  const climate=weather(scene,sky,sun,hemi,sunVector,renderer)
  const blades=grass(scene)
  const frameOffset=new T.Vector3(),pairOffset=new T.Vector3(),probe=new T.Vector3()
  function draw(f:Flight,third:boolean,dt:number,lod:Awaited<ReturnType<typeof createLod>>,player?:Explorer){
    waterTime.value+=dt
    const altitude=f.altitude
    blades(f.p,f.world,altitude)
    wire.visible=f.debug
    if(f.debug&&center.distanceTo(f.p)>2){
      center.copy(f.p)
      const points:number[]=[]
      f.world.triangles(center,8,t=>{
        if(t.closestPointToPoint(center,new T.Vector3()).distanceTo(center)>8)return
        for(const v of [t.a,t.b,t.b,t.c,t.c,t.a])points.push(v.x,v.y,v.z)
      })
      wire.geometry.dispose()
      wire.geometry=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(points,3))
    }
    drone.position.copy(f.p);drone.rotation.y=f.yaw
    rotors.forEach(r=>r.rotation.y+=dt*60)
    camera.rotation.set(f.pitch,f.yaw,f.roll||0,'YXZ')
    camera.position.copy(f.p)
    const pivot=f.p.clone()
    const pair=third&&player?.together
    const portrait=1-T.MathUtils.smoothstep(camera.aspect,.48,1.12)
    if(third&&player)pivot.y-=pair&&player.guitar?.41:.296
    if(pair&&(player.guitar||portrait>0)){
      // Frame both students on narrow screens. Smooth the target in world
      // space so a sudden turn or a short detour does not swing the camera.
      pairOffset.subVectors(player.companion.root.position,player.p)
      pairOffset.y=0
      pairOffset.clampLength(0,1.69).multiplyScalar(.5*(player.guitar?1:portrait))
      if(player.guitar||!wasThird)frameOffset.copy(pairOffset)
      else frameOffset.lerp(pairOffset,1-Math.exp(-9.2*dt))
      // Stop the offset before it can push the camera through a wall.
      for(let i=1;i<=5;i++){
        probe.copy(f.p).addScaledVector(frameOffset,i/5)
        probe.y=pivot.y
        if(f.world.blocked(probe,.18))break
        pivot.x=probe.x;pivot.z=probe.z
      }
    }else frameOffset.setScalar(0)
    if(third){
      const back=new T.Vector3(0,player?.076:.18,1).applyQuaternion(camera.quaternion)
      const distance=!player?cfg.chase:player.guitar?(camera.aspect<.8?3.56:2.41):
        player.riding?3.51:3.09+(pair?portrait*(player.umbrella?1.26:.67):0)
      for(let d=.1;d<=distance;d+=.1){
        probe.copy(pivot).addScaledVector(back,d)
        if(!f.free&&f.world.blocked(probe,.18))break
        camera.position.copy(probe)
      }
    }
    // During the narrow-screen turn past the dorm steps the wall shortens
    // the boom. Keep the nearer companion's shoes inside the lower edge
    // without changing the collision-tested eye or the player's movement.
    if(pair&&portrait>0&&!player.guitar)camera.rotation.x-=.064*portrait
    const chase=third&&camera.position.distanceTo(f.p)>.6
    drone.visible=chase&&!player
    const near=player&&!chase&&!player.riding ? .05 : cfg.near
    if(camera.near!==near){
      camera.near=near
      camera.updateProjectionMatrix()
    }
    player?.camera(chase)
    sky.position.copy(camera.position)
    camera.updateMatrixWorld()
    const depth=f.world.water(camera.position.x,camera.position.z)-camera.position.y
    const light=climate(camera,dt,f.world,detail,depth,chase?0:player?.coverage??0)
    lighting.apply(scene,renderer,sun,hemi,skySettings)
    environment.select(skySettings.cloud)
    const policy=budget.profile
    setSurface(skySettings.rainRate,skySettings.wetness,skySettings.puddleDepth,skySettings.impacts,skySettings.hour)
    const street=!!player&&detail<=1
    const scale=street?detail*.84:detail
    const changed=lod.update(camera,scale,scene.fog instanceof T.FogExp2?scene.fog.density:0)
    const poseElapsed=waterTime.value-lastPose
    const refresh=player?(
      lastPlaying!==player.guitar||lastUmbrella!==player.umbrella||
      poseElapsed>(detail>1?.033:.124)&&(anchor.distanceToSquared(f.p)>.0016||Math.abs(lastAngle-player.yaw)>.018||
        player.guitar||player.together||!player.grounded||
        (player.umbrellaStage!=='held'&&player.umbrellaStage!=='stowed')||poseElapsed>1)):third
    const range=street?56:85
    if(sun.shadow.camera.right!==range){
      Object.assign(sun.shadow.camera,{left:-range,right:range,top:range,bottom:-range})
      sun.shadow.camera.updateProjectionMatrix()
      anchor.setScalar(Infinity)
    }
    if(lighting.refresh(waterTime.value,policy.shadowSeconds,changed,light||refresh||third!==wasThird||anchor.distanceToSquared(f.p)>25)){
      lastAngle=player?.yaw??0
      lastPlaying=!!player?.guitar;lastUmbrella=!!player?.umbrella
      lastPose=waterTime.value
      anchor.copy(f.p)
      lighting.place(sun,sunVector,anchor)
      renderer.shadowMap.needsUpdate=true
    }
    wasThird=third
    if(depth<=0&&detail>=1)reflect(renderer,scene,camera,f.world,lod.prepare,policy,skySettings.wetness)
    else clearMirror()
    lod.prepare(camera,undefined,policy.foliage)
    // The reflection camera has a different view. Cull only for the direct pass.
    // Keep full detail through elevated curtain walls and in high quality captures.
    if((!third||player)&&altitude<5&&detail<=1){
      lod.visibility.hide(camera.position)
      try{renderer.render(scene,camera)}finally{lod.visibility.restore()}
    }else renderer.render(scene,camera)
  }
  return {renderer,scene,draw,quality,camera,climate:skySettings,budget,applyBudget}
}

