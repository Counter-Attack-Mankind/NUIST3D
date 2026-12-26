import {grass} from './grass'
import * as T from 'three'
import {Sky} from 'three/addons/objects/Sky.js'
import {cfg,Flight} from './flight'
import {waterTime,reflect} from './water'

export function graphics(){
  const renderer=new T.WebGLRenderer({antialias:true})
  document.body.prepend(renderer.domElement)
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=.83
  renderer.shadowMap.type=T.PCFShadowMap
  const scene=new T.Scene()
  const camera=new T.PerspectiveCamera(cfg.fov,1,cfg.near,cfg.far)
  const sun=new T.DirectionalLight(0xfff2db,2.05)
  sun.castShadow=true
  sun.shadow.mapSize.setScalar(2048)
  sun.shadow.normalBias=.09
  Object.assign(sun.shadow.camera,{left:-85,right:85,top:85,bottom:-85,near:1,far:400})
  sun.shadow.camera.updateProjectionMatrix()
  scene.add(sun,sun.target,new T.HemisphereLight(0xdceeff,0xc1ad97,1.5))
  const sky=new Sky()
  sky.scale.setScalar(2500)
  const u=sky.material.uniforms
  u.sunPosition.value.set(100,150,65)
  u.mieCoefficient.value=.006;u.rayleigh.value=1.3
  const pm=new T.PMREMGenerator(renderer)
  const env=new T.Scene()
  env.add(sky)
  scene.environment=pm.fromScene(env,.02,1,3000).texture
  scene.environmentIntensity=.035
  pm.dispose()
  scene.add(sky)
  scene.fog=new T.FogExp2(0xd1e2eb,.00135)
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
  function quality(level:string){
    renderer.setPixelRatio(Math.min(devicePixelRatio,Number(level)))
    renderer.shadowMap.enabled=Number(level)>=1
    scene.traverse(o=>{if(o instanceof T.Mesh)o.material.needsUpdate=true})
    resize()
  }
  const wire=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x35ffbf,depthTest:false,transparent:true,opacity:.55}))
  const center=new T.Vector3(Infinity,0,0)
  wire.frustumCulled=false
  scene.add(wire)
  const blades=grass(scene)
  function draw(f:Flight,third:boolean,dt:number){
    waterTime.value+=dt
    blades(f.p,f.world,f.altitude)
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
    camera.rotation.set(f.pitch,f.yaw,0,'YXZ')
    camera.position.copy(f.p)
    if(third){
      const back=new T.Vector3(0,.18,1).applyQuaternion(camera.quaternion)
      for(let d=.1;d<=cfg.chase;d+=.1){
        const test=f.p.clone().addScaledVector(back,d)
        if(!f.free&&f.world.blocked(test,.18))break
        camera.position.copy(test)
      }
    }
    drone.visible=third&&camera.position.distanceTo(f.p)>.6
    sky.position.copy(camera.position)
    sun.target.position.copy(f.p)
    sun.position.set(100,150,65).add(f.p)
    const depth=f.world.water(camera.position.x,camera.position.z)-camera.position.y
    const fog=scene.fog as T.FogExp2
    fog.color.setHex(depth>0?0x145052:0xd1e2eb)
    fog.density=depth>0 ? .13+.035*depth : .00135
    if(depth<=0)reflect(renderer,scene,camera,f.world)
    renderer.render(scene,camera)
  }
  return {renderer,scene,draw,quality}
}

