import {World,type Hit} from './world'
import {Vector3} from 'three'
export const cfg={
  cruise:8,slow:2,fast:24,vertical:4,landing:3,response:7,
  spawn:[-247,73],height:15,max:150,radius:.48,sensitivity:.002,
  fov:75,near:.12,far:3200,chase:4,pitch:-.12,limit:1.5
}
export class Flight {
  debug=false
  free=false
  hit?:Hit
  cost=0
  p=new Vector3()
  velocity=new Vector3()
  yaw=0
  pitch=cfg.pitch
  speed=cfg.cruise
  landing=false
  constructor(public world:World){this.reset()}
  stop(){this.velocity.setScalar(0);this.landing=false}
  reset(){
    this.stop();this.hit=undefined;this.free=false
    const [x,z]=cfg.spawn
    this.p.set(x,this.world.ground(x,z)+cfg.height,z)
    this.yaw=0;this.pitch=cfg.pitch
  }
  get altitude(){return this.p.y-this.world.ground(this.p.x,this.p.z,this.p.y)}
  update(dt:number,keys:Set<string>){
    const down=(k:string)=>Number(keys.has('Key'+k))
    const s=keys.has('ControlLeft')?cfg.slow:keys.has('ShiftLeft')?cfg.fast:this.speed
    const target=new Vector3(down('D')-down('A'),0,down('S')-down('W'))
      .normalize().multiplyScalar(s).applyAxisAngle(new Vector3(0,1,0),this.yaw)
    target.y=(down('E')-down('Q'))*cfg.vertical
    if(target.lengthSq())this.landing=false
    if(this.landing)target.y=-cfg.landing
    if(keys.has('Space')){this.stop();this.hit=undefined;this.cost=0;return}
    this.velocity.lerp(target,1-Math.exp(-cfg.response*dt))
    if(this.velocity.lengthSq()<.0001)this.velocity.setScalar(0)
    const start=performance.now()
    this.hit=undefined
    if(this.free){
      this.p.addScaledVector(this.velocity,dt)
    }else if(this.velocity.lengthSq()){
      const steps=Math.ceil(this.velocity.length()*dt/(cfg.radius*.5))
      for(let i=0;i<steps;i++){
        const next=this.p.clone().addScaledVector(this.velocity,dt/steps)
        for(let j=0;j<5;j++){
          const hit=this.world.contact(next,cfg.radius)
          if(!hit)break
          this.hit=hit
          next.addScaledVector(hit.normal,hit.depth+.0001)
          this.velocity.addScaledVector(hit.normal,-Math.min(0,this.velocity.dot(hit.normal)))
          if(hit.normal.y>.5&&this.landing)this.stop()
          if(j===4&&this.world.blocked(next)){next.copy(this.p);this.stop()}
        }
        if(next.y>130&&this.velocity.y>0){
          const limit=Math.max(-15,this.world.ground(next.x,next.z,next.y))+cfg.max
          if(next.y>limit){next.y=Math.max(this.p.y,limit);this.velocity.y=0}
        }
        // Outside the model there is no ground. Recover only below the entire scene.
        if(next.y < -25){this.reset();break}
        this.p.copy(next)
      }
    }
    this.cost=performance.now()-start
  }
}
