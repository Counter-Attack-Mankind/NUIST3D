import {Vector3,MathUtils} from 'three'
export const cfg={
  cruise:8,slow:2,fast:24,vertical:4,landing:3,response:7,
  spawn:[-247,73],height:15,max:150,radius:.48,sensitivity:.002,
  fov:75,near:.12,far:3200,chase:4,pitch:-.12,limit:1.5
}
type MapData={boxes:number[][],bounds:number[],step:number}
export class World {
  constructor(public data:MapData, public heights:Int16Array){}
  ground(x:number,z:number){
    const {bounds:[left,top,right,bottom],step}=this.data
    const u=(MathUtils.clamp(x,left,right)-left)/step
    const v=(MathUtils.clamp(z,top,bottom)-top)/step
    const w=(right-left)/step+1
    const at=(i:number,j:number)=>this.heights[j*w+i]/100
    const row=(j:number)=>MathUtils.lerp(at(Math.floor(u),j),at(Math.ceil(u),j),u%1)
    return MathUtils.lerp(row(Math.floor(v)),row(Math.ceil(v)),v%1)
  }
  blocked({x,y,z}:Vector3,r=cfg.radius){
    const [l,t,h,b]=this.data.bounds
    return x<l+r||x>h-r||z<t+r||z>b-r||y<this.ground(x,z)+r||
      this.data.boxes.some(([a,,c,d,e,f])=>x>a-r&&x<d+r&&z>c-r&&z<f+r&&y<e+r)
  }
}
export class Flight {
  p=new Vector3()
  velocity=new Vector3()
  yaw=0
  pitch=cfg.pitch
  speed=cfg.cruise
  landing=false
  constructor(public world:World){this.reset()}
  stop(){this.velocity.setScalar(0);this.landing=false}
  reset(){
    this.stop()
    const [x,z]=cfg.spawn
    this.p.set(x,this.world.ground(x,z)+cfg.height,z)
    this.yaw=0;this.pitch=cfg.pitch
  }
  get altitude(){return this.p.y-this.world.ground(this.p.x,this.p.z)}
  update(dt:number,keys:Set<string>){
    const down=(k:string)=>Number(keys.has('Key'+k))
    const s=keys.has('ControlLeft')?cfg.slow:keys.has('ShiftLeft')?cfg.fast:this.speed
    const target=new Vector3(down('D')-down('A'),0,down('S')-down('W'))
      .normalize().multiplyScalar(s).applyAxisAngle(new Vector3(0,1,0),this.yaw)
    target.y=(down('E')-down('Q'))*cfg.vertical
    if(target.lengthSq())this.landing=false
    if(this.landing)target.y=-cfg.landing
    if(keys.has('Space')){this.stop();return}
    this.velocity.lerp(target,1-Math.exp(-cfg.response*dt))
    if(this.velocity.lengthSq()<.0001)this.velocity.setScalar(0)
    const steps=Math.max(1,Math.ceil(this.velocity.length()*dt/(cfg.radius*.5)))
    for(let i=0;i<steps;i++)for(const k of ['x','z','y'] as const){
      if(!this.velocity[k])continue
      const previous=this.p[k]
      this.p[k]+=this.velocity[k]*dt/steps
      if(this.world.blocked(this.p)||this.altitude>cfg.max){
        this.p[k]=previous
        this.velocity[k]=0
        if(k==='y')this.landing=false
      }
    }
  }
}
