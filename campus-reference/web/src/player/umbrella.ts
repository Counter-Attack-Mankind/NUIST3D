import * as T from 'three'
import type {GLTF} from 'three/addons/loaders/GLTFLoader.js'

const ease=T.MathUtils.smoothstep

// One travel coordinate lets a second U reverse direction without restarting a clip.
// The hand arrives before the slide moves and releases only after it stops.
export class Umbrella {
  wanted=false
  travel=0
  reset(){this.wanted=false;this.travel=0}
  update(dt:number){
    if(Number.isFinite(dt)&&dt>0)
      this.travel=T.MathUtils.clamp(this.travel+dt/(this.wanted?1.8:-2),0,1)
  }
  get open(){return T.MathUtils.clamp((this.travel-.29)/.36,0,1)}
  get coverage(){return this.open*ease(this.travel,.69,.977)}
  get right(){return ease(this.travel,0,.135)}
  get left(){return ease(this.travel,.086,.268)*(1-ease(this.travel,.674,.839))}
  get stage(){
    const t=this.travel
    if(t===0)return 'stowed'
    if(t===1)return 'held'
    if(t<.135)return this.wanted?'draw':'stow'
    if(t<.29)return this.wanted?'untie':'bind'
    if(t<.65)return this.wanted?'push':'pull'
    if(t<.72)return this.wanted?'lock':'unlock'
    return this.wanted?'raise':'lower'
  }
}

// Adapted from the kit's umbrella-controller.mjs. Anchors are evaluated in
// character coordinates so scene position, camera angles and scale cancel.
export class Mechanism {
  root=new T.Group()
  grip=new T.Vector3()
  sleeve=new T.Vector3()
  private slide:T.Object3D
  private handle:T.Object3D
  private mixer:T.AnimationMixer
  private action:T.AnimationAction
  private duration:number
  private progress=-1
  constructor({scene,animations}:GLTF){
    this.root.add(scene)
    this.root.name='Straight umbrella'
    this.root.visible=false
    const tracks=['Panels_Ribs_Stays','Runner'].flatMap(name=>{
      const clip=animations.find(c=>c.name===name)
      if(!clip)throw Error('Missing umbrella clip '+name)
      return clip.tracks.map(t=>t.clone())
    })
    const start=Math.min(...tracks.map(t=>t.times[0]))
    for(const t of tracks)t.shift(-start)
    const clip=new T.AnimationClip('Umbrella',-1,tracks)
    this.duration=clip.duration
    this.mixer=new T.AnimationMixer(scene)
    this.action=this.mixer.clipAction(clip).setLoop(T.LoopOnce,1)
    this.action.clampWhenFinished=true
    this.action.play().paused=true
    const anchor=(name:string)=>{
      const node=scene.getObjectByName(name)
      if(!node)throw Error('Missing umbrella anchor '+name)
      return node
    }
    this.handle=anchor('Grip_R')
    this.slide=anchor('Slide_L')
    anchor('Latch')
  }
  private local(o:T.Object3D,p:T.Vector3){
    p.set(0,0,0)
    for(let n:T.Object3D|null=o;n;n=n.parent){
      n.updateMatrix()
      p.applyMatrix4(n.matrix)
      if(n===this.root)break
    }
  }
  pose(state:Umbrella,bob:number,sway:number){
    const {travel,open}=state
    this.root.visible=travel>0
    if(!this.root.visible)return
    if(open!==this.progress){
      this.action.time=open*this.duration
      this.mixer.update(0)
      this.progress=open
    }
    const draw=ease(travel,0,.257),raise=ease(travel,.72,1)
    // Lift before pushing. As the runner rises, draw the grip in so the
    // left hand stays within reach and the expanding ribs clear the face.
    const retract=ease(travel,.406,.614)
    // Present the runner to the left hand, forward of the eye. Fade out
    // these offsets as the right hand lifts the canopy into its held pose.
    const offer=draw*(1-raise)
    this.root.position.set(.315-.228*draw+.124*raise+sway*.38-.064*offer,
      .795+.766*draw-.309*retract+.285*raise+bob*(1-.48*raise),
      -.043-.312*draw+.082*retract-.072*raise-.097*retract*offer)
    this.root.rotation.set(-1.29+.85*draw+.44*retract-.026*raise,
      0,.18*draw-.083*raise+sway*.64+.164*offer)
    this.local(this.handle,this.grip)
    this.local(this.slide,this.sleeve)
  }
}
