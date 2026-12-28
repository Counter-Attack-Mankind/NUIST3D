// Raw GLB check, no campus material overrides, shadows, instancing or LOD.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

export async function inspect(){
  const renderer=new T.WebGLRenderer({antialias:true})
  renderer.setSize(innerWidth,innerHeight)
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=.83
  document.body.style.margin='0'
  document.body.append(renderer.domElement)
  const world=new T.Scene()
  const camera=new T.PerspectiveCamera(75,innerWidth/innerHeight,.12,3200)
  const sun=new T.DirectionalLight(0xfff2db,2.05)
  sun.position.set(100,150,65)
  world.background=new T.Color(0xd1e2eb)
  const gltf=await new GLTFLoader().loadAsync('/campus.glb')
  world.add(sun,new T.HemisphereLight(0xdceeff,0xc1ad97,1.5),gltf.scene)
  return ([x,y,z,a,b]:number[])=>{
    camera.position.set(x,y,z)
    camera.rotation.set(b,a,0,'YXZ')
    renderer.render(world,camera)
  }
}
