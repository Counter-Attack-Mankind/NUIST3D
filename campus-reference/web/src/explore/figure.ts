import * as T from 'three'
import {accessories} from './props'
import {EYES,type Footing} from './motion'
import {loadStudent} from '../player/rig'
import type {Umbrella} from '../player/umbrella'
import {SHADOW,MIRROR} from '../lod/grove'
import type {Ride} from './fleet'
import {Form,V} from './form'
const up=V(0,1,0),v=V(),unit=V()

function outfit(parent:T.Group,friend:boolean){
  const pants=friend?0x514844:0x384656,shirt=friend?0xc88462:0x316462
  const shoes=0xe6e0cf,trim=friend?0xffe9c4:0xdce6d7,skin=0xd89971
  const hair=friend?0x33252a:0x201d24
  const form=new Form()
  form.lathe(pants,[[.809,.118,.094],[.846,.164,.122,.01],[.92,.167,.126],[1.01,.149,.112]])
  form.lathe(shirt,[[.91,.173,.141],[.94,.181,.14],[.955,.173,.129],[.971,.175,.139],[1.01,.18,.143],
    [1.1,.163,.129],[1.22,.172,.137,-.005],[1.33,.195,.127],[1.383,.192,.111],[1.41,.13,.103],[1.435,.074,.073]])
  form.lathe(skin,[[1.378,.069,.061],[1.46,.059,.062],[1.53,.063,.069]])
  if(friend){
    // Ribbed collar and cross-body bag.
    form.lathe(trim,[[1.394,.116,.106],[1.423,.104,.097],[1.47,.078,.082]])
    form.rod(0x553c36,V(-.18,1.015,-.085),V(.14,1.383,-.106),.013)
      .rod(0x553c36,V(-.17,1.015,.083),V(.14,1.383,.089),.014)
      .oval(0x563d30,-.158,.986,.001,.069,.109,.125)
  }else{
    form.lathe(0x234745,[[1.322,.178,.119,.068],[1.37,.195,.137,.059],[1.42,.17,.137,.045],[1.461,.1,.098,.017]])
    form.rod(0x203531,V(0,.93,-.135),V(0,1.38,-.129),.003)
    for(const s of [-1,1]){
      form.rod(trim,V(.038*s,1.411,-.116),V(.043*s,1.238,-.142),.003)
      form.rod(0x1e413e,V(.116*s,.992,-.109),V(.067*s,1.08,-.122),.007)
    }
    form.oval(trim,.1,1.295,-.116,.026,.009,.008,-.23)
  }
  const chest=form.finish(parent)
  form.lathe(skin,[[1.473,.032,.046,-.038],[1.497,.057,.072,-.024],[1.538,.076,.086,-.013],[1.59,.084,.093,-.004],[1.656,.085,.094],[1.69,.074,.072],[1.715,.024,.03]])
  form.oval(hair,0,1.651,.02,.095,.079,.103)
    .oval(hair,0,1.603,.062,.091,.103,.066)
    .oval(hair,.021,1.669,-.067,.079,.033,.042,-.316)
    .oval(hair,-.057,1.67,-.063,.044,.035,.038,.576)
  for(const s of [-1,1]){
    form.oval(skin,s*.084,1.575,0,.011,.024,.015)
    form.oval(0x36232a,s*.033,EYES-.021,-.09,.011,.0044,.004)
    form.oval(hair,s*.036,EYES-.002,-.09,.019,.003,.003,s*.118)
    form.oval(hair,s*.078,1.621,-.014,.013,.053,.042,s*.09)
  }
  form.oval(0xc47f60,0,1.562,-.099,.011,.014,.008)
    .oval(0x934e42,0,1.531,-.102,.018,.003,.003)
  if(friend)form.lathe(hair,[[1.294,.056,.037,.151],[1.409,.091,.047,.134],[1.59,.094,.07,.06],[1.651,.085,.075,.048]])
  const head=form.finish(parent)
  const limbs=[-1,1].map(s=>{
    const thigh=form.lathe(pants,[[-.035,.043,.048],[.015,.063,.068],[.1,.068,.076],[.27,.083,.093],[.411,.092,.099],[.46,.069,.077]],14).finish(parent)
    const calf=form.lathe(pants,[[-.033,.052,.057],[.016,.055,.061],[.047,.062,.067],[.07,.054,.059],[.217,.069,.077,.005],[.33,.067,.073],[.397,.062,.067],[.436,.05,.058]],14).finish(parent)
    form.lathe(0xbebab1,[[-.079,.048,.119,-.047],[-.068,.054,.134,-.053],[-.047,.054,.135,-.054]])
    form.lathe(shoes,[[-.05,.054,.134,-.054],[-.02,.054,.124,-.047],[.01,.051,.083,-.017],[.042,.046,.064]])
    form.rod(shirt,V(.051*s,-.026,-.1),V(.05*s,.008,.03),.006)
    const shoe=form.finish(parent)
    const arm=form.lathe(shirt,[[-.031,.053,.055],[.024,.06,.066],[.086,.055,.064],[.22,.07,.073],[.288,.069,.072],[.33,.058,.066],[.346,.026,.032]],14).finish(parent)
    const fore=form.lathe(shirt,[[0,.037,.042],[.04,.044,.046],[.055,.054,.057],[.174,.061,.06],[.242,.058,.059],[.28,.052,.058]],14).finish(parent)
    const hand=form.oval(skin,0,.022,0,.036,.067,.045).oval(skin,-s*.029,.014,-.026,.017,.034,.021).finish(parent)
    return {s,thigh,calf,shoe,arm,fore,hand}
  })
  return {chest,head,limbs}
}

// Solve the hinge analytically. The pole vector disambiguates elbow and knee bend.
const mid=V(),axis=V(),pole=V(),a=V(),b=V()
function bone(o:T.Mesh,from:T.Vector3,to:T.Vector3,len:number){
  o.position.copy(from)
  unit.subVectors(to,from)
  o.scale.y=unit.length()/len
  o.quaternion.setFromUnitVectors(up,unit.normalize())
}
function bend(start:T.Vector3,end:T.Vector3,upper:T.Mesh,lower:T.Mesh,l1:number,l2:number,z:number,x:number){
  axis.subVectors(end,start)
  const d=Math.max(axis.length(),.0001)
  axis.divideScalar(d)
  pole.set(x,0,z)
  pole.addScaledVector(axis,-pole.dot(axis)).normalize()
  const t=d>=l1+l2?d*l1/(l1+l2):(l1*l1-l2*l2+d*d)/(2*d)
  mid.copy(start).addScaledVector(axis,t).addScaledVector(pole,Math.sqrt(Math.max(0,l1*l1-t*t)))
  bone(upper,mid,start,l1)
  bone(lower,end,mid,l2)
}

const contactShade=new T.ShaderMaterial({
  transparent:true,depthWrite:false,
  vertexShader:`varying vec2 st;
    void main(){st=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 st;void main(){
    float k=max(0.,1.-dot(st,st));
    gl_FragColor=vec4(.038,.042,.056,.548*k*k);
  }`
})
const shadePlane=new T.PlaneGeometry(.936,.694).rotateX(-Math.PI/2)
export class Student{
  root=new T.Group()
  private body=new T.Group()
  private parts:ReturnType<typeof outfit>
  private props?:ReturnType<typeof accessories>
  private shadow=new T.Mesh(shadePlane,contactShade)
  private step=0
  private clock=0
  private power=0
  private friend:boolean
  private rig?:Awaited<ReturnType<typeof loadStudent>>
  private pending?:Promise<boolean>
  private walking=false
  private third=false
  private air=0
  private forward=1
  private side=0
  get loaded(){return !!this.rig}
  get ready(){
    if(this.friend)return Promise.resolve(false)
    return this.pending??=loadStudent().then(rig=>{
      this.rig=rig
      rig.root.visible=rig.prop.root.visible=false
      this.root.add(rig.root,rig.prop.root)
      return true
    }).catch(error=>{
      console.warn('Student asset unavailable',error)
      return false
    })
  }
  rest(){
    this.air=this.step=this.power=0
    if(this.rig)this.rig.prop.root.visible=false
  }
  eye=V()
  constructor(scene:T.Scene,friend=false){
    this.friend=friend
    this.root.name=friend?'同行者':'步行者'
    this.root.visible=false
    scene.add(this.root)
    this.root.add(this.body,this.shadow)
    this.shadow.position.y=.009
    this.parts=outfit(this.body,friend)
    // Retain the existing head for third-person, mirror and shadow passes.
    this.root.add(this.parts.head)
    if(friend)this.root.scale.setScalar(.948)
    this.props=accessories(this.root,friend)
  }
  view(third:boolean){
    this.third=third
    this.body.visible=this.friend||(!this.walking&&third)
    const layers=this.parts.head.layers
    layers.set(SHADOW)
    layers.enable(MIRROR)
    if(third||this.friend)layers.enable(0)
  }
  pose(p:T.Vector3,yaw:number,speed:number,dt:number,mode?:Ride,phase=0,rain=false,guitar=false,
    umbrella?:Umbrella,foot?:Footing,velocity?:T.Vector3){
    this.root.visible=true
    this.root.position.copy(p)
    const onFoot=!this.friend&&!mode&&!guitar
    if(onFoot&&!this.pending)void this.ready
    const rig=onFoot?this.rig:undefined
    this.walking=!!(rig&&umbrella&&foot&&velocity)
    if(this.rig){
      this.rig.root.visible=this.walking
      if(!this.walking)this.rig.prop.root.visible=false
    }
    this.view(this.third)
    this.shadow.visible=foot?.grounded??true
    this.shadow.scale.z=mode?2.35:1
    this.shadow.position.z=mode?.1:-.031
    this.root.rotation.y=yaw
    const {chest,head,limbs}=this.parts
    const drive=!!mode,bike=mode==='bike'
    this.clock+=dt
    const t=this.clock
    const run=Math.min(1,Math.max(0,(speed-1.8)/1.35))
    this.step+=speed*dt*Math.PI/(.707+run*.406)
    this.power=T.MathUtils.damp(this.power,drive?0:Math.min(1,speed/.857),17,dt)
    const u=this.power
    const breathe=Math.sin(t*2.26)*.004*(1-u)
    const sway=Math.cos(this.step)*.021*u
    const bob=drive?0:-Math.cos(this.step*2)*(.018+.016*run)*u
    const hipY=(drive?(bike?1.049:.869):.901)+bob
    const hipZ=drive?(bike?.239:.305):0
    const lean=drive?(bike?.345:.183):.026+.117*run
    chest.rotation.set(-lean,-sway*4,-sway*.52,'YXZ')
    chest.position.set(sway,hipY,hipZ).sub(v.set(0,.9,0).applyQuaternion(chest.quaternion))
    chest.position.y+=breathe
    const torso=(x:number,y:number,z:number)=>v.set(x,y,z).applyQuaternion(chest.quaternion).add(chest.position)
    head.rotation.set(-.047+(guitar?-.101:0),.093*Math.sin(.897*t)*(1-u),sway*.71)
    head.position.copy(torso(0,1.48,-.015)).sub(v.set(0,1.48,0).applyQuaternion(head.quaternion))
    this.eye.set(0,EYES,-.104).applyQuaternion(head.quaternion).add(head.position)
    this.eye.y-=bob*.69
    if(this.props){
      this.props.umbrella.visible=rain&&!this.walking
      this.props.instrument.visible=guitar
      this.props.umbrella.position.set(.156,1.202+bob,-.211)
      this.props.umbrella.rotation.z=(this.friend?-.018:.203)+sway*.44
    }
    if(rig&&umbrella&&foot&&velocity){
      const c=Math.cos(yaw),sn=Math.sin(yaw)
      if(speed>.001){
        this.forward=-(velocity.x*sn+velocity.z*c)/speed
        this.side=(velocity.x*c-velocity.z*sn)/speed
      }
      this.air=T.MathUtils.damp(this.air,foot.grounded?0:1,15,dt)
      const weight=u*(1-this.air)
      const squat=-.058*Math.sin(foot.landing*Math.PI)
      const hip=squat-.01-(.024+.023*run)*weight+bob*.61
      head.position.set(0,hip+.041,-.047)
      this.eye.set(0,EYES,-.126)
      rig.pose({phase:this.step,weight,run,air:this.air,bob:hip,sway,
        forward:this.forward,side:this.side,umbrella,
        floor:foot.grounded?(x,z)=>foot.floor(p.x+c*x+sn*z,p.z-sn*x+c*z):undefined})
      return
    }
    for(const {s,thigh,calf,shoe,arm,fore,hand} of limbs){
      const f=this.step+(s<0?Math.PI:0)
      const swing=Math.cos(f)*u
      const lift=Math.max(0,Math.sin(f))*u
      a.set(.091*s+sway,hipY,hipZ)
      b.set(.113*s,.08+lift*lift*(.113+run*.19),(.344+.118*run)*swing)
      if(bike){
        const q=phase*.36+(s<0?Math.PI:0)
        b.set(.143*s,.415+.166*Math.sin(q),.135+.166*Math.cos(q))
      }else if(drive)b.set(.128*s,.324,-.051)
      shoe.position.copy(b)
      shoe.rotation.set(drive?(bike?(b.y-.4)*.42:0):-lift*(.54+run*.35),-.061*s,0)
      bend(a,b,thigh,calf,.423,.405,-1,.058*s)
      a.copy(torso(.182*s,1.352,0))
      b.set(s*.229,.755+.072*Math.abs(swing)+.072*run,-.087-.238*swing)
      if(drive)b.set(s*.257,bike?1.081:1.006,bike?-.284:-.305)
      if(rain&&s===1)b.set(.156,1.2+bob,-.21)
      if(guitar)b.set(s===1?.217:-.217+.035*Math.sin(t*2),s===1?1.071+.064*Math.cos(t*8.21):1.162,s===1?-.306:-.279)
      hand.position.copy(b)
      hand.rotation.x=drive||guitar?1.092:.24
      b.lerp(a,.096)
      bend(a,b,arm,fore,.296,.26,1,.41*s)
    }
  }
}
