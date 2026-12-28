import * as T from 'three'
import {cfg,type Flight} from '../flight'
import {climate} from './weather'
import {Umbrella} from '../player/umbrella'
import {Student} from './figure'
import {Fleet,type Ride} from './fleet'
import {Footing,EYES,angle} from './motion'
import {first,second,places,type Place,type Waypoint} from './path'
import type {Ambience} from './audio'

const damping=T.MathUtils.damp
const delta=(p:T.Vector3,w:Waypoint)=>Math.hypot(w[0]-p.x,w[1]-p.z)
const v=new T.Vector3()
const yawTo=(p:T.Vector3,w:Waypoint)=>Math.atan2(p.x-w[0],p.z-w[1])
const ahead=(yaw:number)=>v.set(-Math.sin(yaw),0,-Math.cos(yaw))
type QueuePoint={p:T.Vector3,yaw:number}
export type Position='drone'|'foot'|Ride

export class Explorer{
  foot:Footing
  private other:Footing
  student:Student
  companion:Student
  active=false
  private readonly canopy=new Umbrella()
  private spaceHeld=false
  private jumpPressed=false
  get umbrella(){return this.canopy.wanted}
  get canopyOpen(){return this.canopy.open}
  get coverage(){return this.canopy.coverage}
  get umbrellaStage(){return this.canopy.stage}
  get grounded(){return this.foot.grounded}
  get verticalVelocity(){return this.foot.verticalVelocity}
  requestJump(){
    if(this.mode==='foot'&&!this.guitar&&!this.guiding&&this.grounded&&!this.spaceHeld)
      this.jumpPressed=true
  }
  private clearPose(){
    this.canopy.reset()
    this.spaceHeld=this.jumpPressed=false
    this.foot.stopJump()
    this.student.rest()
  }
  guitar=false
  together=false
  guiding=false
  private journey?:Waypoint[]
  private destination=0
  private speed=0
  yaw=0
  private partnerYaw=0
  private trail:QueuePoint[]=[]
  private followTime=0
  private looking=0
  private smoothed=0
  private previous=new T.Vector3()
  private respawn=new T.Vector3()
  private orientation=0
  private stuck=0
  get p(){return this.foot.p}
  get mode():Position{return !this.active?'drone':!this.fleet.active?'foot':this.fleet.active.model?'scooter':'bike'}
  get riding(){return !!this.fleet.active}
  get name(){return {foot:'步行',bike:'共享单车',scooter:'共享电瓶车',drone:'无人机'}[this.mode]}
  get nearMeet(){return delta(this.p,first[first.length-1])<9}
  get nearLake(){return delta(this.p,places.lake.p)<12}
  constructor(private f:Flight,private scene:T.Scene,public fleet:Fleet,private audio:Ambience,private message:(s:string)=>void){
    this.foot=new Footing(f.world);this.other=new Footing(f.world)
    this.student=new Student(scene)
    this.companion=new Student(scene,true)
  }
  private stand(p:T.Vector3,yaw:number){
    if(this.riding)this.fleet.park()
    this.active=true
    this.clearPose()
    this.play(false)
    this.f.stop();this.f.hit=undefined;this.f.free=false;this.f.roll=0
    this.f.pitch=-.16
    this.f.yaw=this.yaw=yaw
    this.speed=0;this.smoothed=p.y;this.stuck=0
    this.foot.place(p)
    this.respawn.copy(p);this.orientation=yaw
    this.guiding=false;this.journey=undefined
    this.invite(false)
    this.update(0,new Set())
  }
  spawn(x:number,z:number,yaw:number,ceiling=1.49,radius=3){
    const dest=this.foot.find(x,z,ceiling,radius)
    if(!dest){this.message('脚下没有足够的站立空间，请换一个位置');return false}
    this.stand(dest,yaw)
    return true
  }
  visit(key:Place){
    const {p,yaw}=places[key]
    const ok=this.spawn(p[0],p[1],yaw)
    if(ok&&key==='north')this.f.pitch=.072
    return ok
  }
  land(){
    const {p,yaw}=this.f
    if(this.spawn(p.x,p.z,yaw,Math.min(p.y+.06,p.x>364?-7.6:1.51),4.75))return true
    return this.spawn(p.x,p.z,yaw,p.y+.07,2.67)
  }
  fly(){
    const {f}=this
    if(this.riding)this.fleet.park()
    this.play(false)
    this.invite(false)
    this.clearPose()
    this.active=this.guiding=this.student.root.visible=false
    this.journey=undefined
    f.stop();f.hit=undefined;f.roll=0
    if(f.world.blocked(f.p)){
      const y=f.p.y
      while(f.world.blocked(f.p)&&f.p.y<y+4.9)f.p.y+=.33
      if(f.world.blocked(f.p))f.reset()
    }
  }
  reset(){
    if(this.active)this.stand(this.respawn.clone(),this.orientation)
    else this.f.reset()
  }
  toggleUmbrella(){
    if(!this.active||this.riding||this.guitar){this.message('请先进入步行模式并收起吉他');return}
    if(!this.umbrella&&!this.foot.canopyClear()){this.message('上方空间不足，请移至开阔处');return}
    this.canopy.wanted=!this.umbrella
    this.message(this.umbrella?'正在撑伞':'正在收伞')
  }
  invite(enable=!this.together){
    if(enable&&(!this.active||this.riding))return false
    this.together=enable
    this.trail.length=0;this.followTime=0
    this.companion.root.visible=enable
    if(enable){
      const {x,y,z}=this.p
      for(const direction of [this.yaw+Math.PI*1.5,this.yaw+.5*Math.PI,this.yaw+Math.PI]){
        const t=ahead(direction)
        const point=this.other.find(x+t.x*1.081,z+t.z*1.081,y+.221,.76,y)
        if(!point||point.distanceTo(this.p)<.611)continue
        this.other.place(point)
        this.partnerYaw=this.yaw+Math.PI
        this.companion.pose(point,this.partnerYaw,0,0)
        return true
      }
      this.together=this.companion.root.visible=false
      this.message('身旁空间过窄，请到空地再邀请')
    }
    return false
  }
  play(on=!this.guitar){
    if(on&&(!this.active||this.riding)){this.message('请先下车，步行到演奏的位置');return}
    if(this.guitar===on||on&&!this.grounded)return
    this.guitar=on
    this.audio.playLocal(on)
    if(on){
      this.clearPose();this.guiding=false;this.speed=0
      if(this.together){
        const p=this.other.p
        this.yaw=Math.atan2(this.p.x-p.x,this.p.z-p.z)
      }
      this.f.yaw=this.yaw+(this.together?1.94:2.31)
      this.f.pitch=-.19
      this.message(this.audio.hasFile?'正在播放所选本地音乐':'吉他演奏 · 可在暂停面板选择本地音乐')
    }else this.f.yaw=this.yaw
  }
  start(section:'first'|'second'){
    const path=section==='first'?first:second
    const [x,z]=path[0]
    if(!this.spawn(x,z,places[section==='first'?'start':'meet'].yaw))return false
    if(section==='second')this.invite(true)
    this.journey=path;this.destination=1
    this.guiding=true;this.looking=0
    this.f.yaw=this.yaw=yawTo(this.p,path[1])
    this.message(section==='first'?'前往文 10 · 手动移动可停下':'结伴前往天鹅湖 · 手动移动可停下')
    return true
  }
  guide(){
    if(!this.grounded)return
    if(this.guitar){this.play(false);return}
    if(this.guiding){this.guiding=false;return}
    if(this.riding||this.guitar){this.message('请先回到步行状态');return}
    if(this.journey){
      this.guiding=true;this.stuck=0;return
    }
    if(!this.active||delta(this.p,first[0])<4){this.start('first');return}
    if(this.nearMeet){
      if(delta(this.p,second[0])<.01&&this.together){
        this.journey=second;this.destination=1;this.guiding=true;this.looking=0;this.stuck=0
        this.message('结伴前往天鹅湖 · 手动移动可停下')
      }else this.start('second')
      return
    }
    if(this.nearLake){this.play();return}
    this.message('请从暂停面板选择一段漫步路线')
  }
  get guideLabel(){
    if(this.guiding)return '停下'
    if(this.journey)return '继续走'
    if(this.active&&this.nearMeet)return '去湖边'
    if(this.active&&this.nearLake)return this.guitar?'收琴':'弹吉他'
    return '漫步'
  }
  get remaining(){return this.journey?.slice(this.destination)??[]}
  get directions(){
    if(!this.active||!this.journey)return ''
    const path=this.journey
    let d=delta(this.p,path[this.destination])
    for(let i=this.destination+1;i<path.length;i++)d+=Math.hypot(path[i-1][0]-path[i][0],path[i-1][1]-path[i][1])
    const a=-angle(this.f.yaw,yawTo(this.p,path[this.destination]))
    const arrow='↑↗→↘↓↙←↖'[(Math.round(a*4/Math.PI)+8)%8]
    return arrow+'  '+(path===first?'文园 10 幢':'天鹅湖木栈道')+'　'+Math.ceil(d)+' m'
  }
  look(){this.looking=2.77}
  // Take an existing parked model. Find a clear aisle beside its stand and test
  // the front wheel ahead so the initial heading does not point at the next bike.
  mount(kind?:Ride,locate=false){
    if(this.riding)return this.dismount()
    if(!this.grounded)return false
    if(this.guitar)this.play(false)
    const p=this.active?this.p:this.f.p
    const bike=locate?this.fleet.vehicles.filter(o=>(kind==='bike')===(o.model===0))
      .sort((a,b)=>a.p.distanceToSquared(p)-b.p.distanceToSquared(p))[0]:this.fleet.closest(p,kind)
    if(!bike){this.message('走近车棚或路边的共享车，再按 E 骑行');return false}
    const q=bike.p
    const probe=new Footing(this.f.world)
    let start:T.Vector3|undefined,yaw=0
    const forward=locate?bike.yaw:this.f.yaw
    const dirs=[forward,bike.yaw,bike.yaw+Math.PI,bike.yaw+1.571,bike.yaw-1.571]
    for(const r of [1.78,2.63,3.61,4.76]){
      for(const a of dirs){
        const dest=probe.find(q.x-Math.sin(a)*r,q.z-Math.cos(a)*r,q.y+.34,.45,q.y)
        if(!dest)continue
        for(const b of [a,...dirs]){
          probe.place(dest)
          if(/Grass|草|board|timber/.test(probe.surface))continue
          if(!probe.advance(-Math.sin(b)*2.66,-Math.cos(b)*2.66,true,b))continue
          start=dest;yaw=b;break
        }
        if(start)break
      }
      if(start)break
    }
    if(!start){this.message('附近没有可起步的空位，请换辆车');return false}
    this.stand(start,yaw)
    this.fleet.take(this.scene,bike)
    this.update(0,new Set())
    this.message(this.name+' · 前进加速，左右转向，空格刹车')
    return true
  }
  dismount(){
    const {x,y,z}=this.p
    for(const side of [1,-1,2,-2]){
      const pos=this.foot.find(x+Math.cos(this.yaw)*.864*side,z-Math.sin(this.yaw)*.864*side,y+.196,.358,y)
      if(pos&&pos.distanceTo(this.p)>.562){
        this.stand(pos,this.yaw)
        this.message('已停车 · 靠近可再次骑行')
        return true
      }
    }
    this.message('两侧空间不足，请在空地停车')
    return false
  }
  private partner(dt:number,speed:number){
    const pos=this.other.p
    const previous=this.trail.at(-1)
    if((this.grounded||!previous)&&(!previous||previous.p.distanceTo(this.p)>.17))this.trail.push({p:this.p.clone(),yaw:this.yaw})
    const d=pos.distanceTo(this.p)
    const move=speed>.07||d>1.32
    let step=0
    if(move){
      const snap=this.trail[Math.max(0,this.trail.length-4)]
      const side=.929+.367*this.canopyOpen
      // Keep to the right except at narrow turns, then follow the traversed line.
      const ox=Math.cos(snap.yaw)*side,oz=-Math.sin(snap.yaw)*side
      const x=pos.x,z=pos.z
      for(const s of [1,.61,0]){
        const dx=snap.p.x+ox*s-x,dz=snap.p.z+oz*s-z
        const l=Math.hypot(dx,dz)
        if(l<.099)break
        const amount=Math.min(l,Math.max(1.49,speed+.36)*(d>2.14?1.42:1)*dt)/l
        if(this.other.advance(dx*amount,dz*amount)&&Math.hypot(pos.x-x,pos.z-z)>amount*l*.34)break
      }
      step=dt?Math.hypot(pos.x-x,pos.z-z)/dt:0
      if(step>.02)this.partnerYaw+=angle(this.partnerYaw,Math.atan2(x-pos.x,z-pos.z))*Math.min(1,dt*6.5)
    }else this.partnerYaw+=angle(this.partnerYaw,Math.atan2(pos.x-this.p.x,pos.z-this.p.z))*Math.min(1,dt*4.1)
    this.followTime=d>3.02?this.followTime+dt:0
    if(this.followTime>1.01){
      // Regroup on a previously traversed footprint, including the correct level.
      const past=this.trail.find(pt=>pt.p.distanceTo(this.p)<1.5)
      if(past)this.other.place(past.p)
      this.followTime=0
    }
    if(this.trail.length>26)this.trail.shift()
    this.companion.pose(pos,this.partnerYaw,step,dt,undefined,0,this.coverage>.5&&climate.wet)
  }
  update(dt:number,keys:Set<string>,mx=0,my=0){
    const {f,foot,p}=this
    const before=performance.now()
    const held=keys.has('Space')
    if(held)this.requestJump()
    this.spaceHeld=held
    const jump=this.jumpPressed
    this.jumpPressed=false
    if(this.umbrella&&!foot.canopyClear())this.canopy.wanted=false
    this.canopy.update(dt)
    this.looking-=dt
    const has=(k:string)=>Number(keys.has(k))
    const dx=T.MathUtils.clamp(mx+has('KeyD')-has('KeyA'),-1,1)
    const dz=T.MathUtils.clamp(my+has('KeyW')-has('KeyS'),-1,1)
    const magnitude=Math.min(1,Math.hypot(dx,dz))
    if(magnitude){
      this.guiding=false
      if(this.guitar)this.play(false)
    }
    this.previous.copy(p)
    const riding=this.riding
    const mode=riding?this.mode as Ride:undefined
    if(riding){
      const target=keys.has('Space')?0:dz>0?(mode==='bike'?5.74:8.14)*dz:dz*1.39
      this.speed=damping(this.speed,target,keys.has('Space')?11:dz<0?4.2:dz?1.3:.88,dt)
      if(Math.abs(this.speed)<.017)this.speed=0
      const yaw=this.yaw-dx*(2.12-Math.abs(this.speed)*.116)*dt*Math.sign(this.speed||1)
      const dir=ahead(yaw).multiplyScalar(this.speed*dt)
      if(!foot.advance(dir.x,dir.z,true,yaw))this.speed=0
      else this.yaw=yaw
      if(this.looking<0&&Math.abs(this.speed)>.19)f.yaw+=angle(f.yaw,this.yaw)*Math.min(1,dt*6.1)
      this.fleet.pose(p,this.yaw,this.speed,dt,dx*this.speed*-.024)
    }else if(this.guiding&&this.journey){
      const path=this.journey
      const goal=path[this.destination]
      const a=yawTo(p,goal),l=delta(p,goal)
      const d=Math.min(l,(keys.has('ShiftLeft')?3.41:1.53)*dt)
      this.yaw+=angle(this.yaw,a)*Math.min(1,dt*9)
      if(this.looking<0)f.yaw+=angle(f.yaw,a)*Math.min(1,dt*3.34)
      const moved=foot.advance(-Math.sin(a)*d,-Math.cos(a)*d)
      if(delta(p,goal)<.004){
        if(++this.destination>=path.length){
          this.journey=undefined;this.guiding=false
          if(path===first){
            this.invite(true)
            this.message('到达文 10 · 选择「去湖边」或按 G 结伴出发')
          }else{
            this.yaw=f.yaw=places.lake.yaw
            this.message('到达天鹅湖 · 选择「弹吉他」或按 J 演奏')
          }
        }
      }
      if(moved&&l-delta(p,goal)>d*.18)this.stuck=0
      else if((this.stuck+=dt)>.67){this.guiding=false;this.message('前方有障碍，绕开后可继续漫步')}
    }else if(!this.guitar){
      const a=f.yaw-Math.atan2(dx,dz)
      const d=(has('ShiftLeft')?3.59:has('ControlLeft')?.79:1.57)*dt*magnitude
      // Keep side and reverse strides relative to the torso, not the camera pitch.
      const turn=angle(this.yaw,f.yaw)
      const lag=magnitude?0:.32
      this.yaw+=(turn-T.MathUtils.clamp(turn,-lag,lag))*(1-Math.exp(-(magnitude?12:6)*dt))
      foot.walk(dt,-Math.sin(a)*d,-Math.cos(a)*d,jump)
    }
    f.velocity.subVectors(p,this.previous).multiplyScalar(dt?1/dt:0)
    f.velocity.y=0
    const speed=f.velocity.length()
    if(this.together)this.partner(dt,speed)
    this.student.pose(p,this.yaw,speed,dt,mode,this.fleet.phase,this.umbrella,this.guitar,this.canopy,foot,f.velocity)
    if(riding)this.student.root.rotation.copy(this.fleet.active!.body!.rotation)
    this.smoothed=this.grounded&&!foot.landing?damping(this.smoothed,p.y,21,dt):p.y
    const eye=this.student.eye
    f.p.copy(p)
    f.p.y=this.smoothed+(mode?eye.y:EYES)
    if(mode)f.p.addScaledVector(ahead(this.yaw),-eye.z)
    else if(!this.guitar){
      const lean=.193*T.MathUtils.smoothstep(-f.pitch,.47,1.16)
      const dir=ahead(this.yaw)
      f.p.addScaledVector(dir,.126)
      if(lean>0){
        const probe=f.p.clone()
        for(let i=1;i<=4;i++){
          probe.addScaledVector(dir,lean/4)
          if(f.world.blocked(probe,.071))break
          f.p.copy(probe)
        }
      }
    }
    f.hit=foot.hit
    f.cost=performance.now()-before
  }
  camera(third:boolean){
    this.student.view(third)
  }
}
