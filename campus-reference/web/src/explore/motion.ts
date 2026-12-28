import * as T from 'three'
import type {World,Hit} from '../world'

export const HEIGHT=1.73
// MPFB eye joint 1.620 m above the origin, sole at -0.017 m.
export const EYES=1.637
const n=new T.Vector3(),point=new T.Vector3()
const heading=new T.Vector3()
const vec=new T.Vector3()
export const angle=(a:number,b:number)=>Math.atan2(Math.sin(b-a),Math.cos(b-a))

// Always start the ray just above the current floor. Using the world maximum would
// put a walker on the bridge or above the canopy at a dorm instead of under it.
export class Footing{
  readonly p=new T.Vector3()
  surface=''
  hit?:Hit
  grounded=true
  verticalVelocity=0
  landing=0
  private previousGround=new T.Vector3()
  private trial=new T.Vector3()
  constructor(private world:World){}
  canStand(p:T.Vector3,height=HEIGHT,r=.226){
    if(!Number.isFinite(p.y))return false
    const low=.226+r,high=height-r
    const count=Math.ceil((high-low)/(r*1.82))
    for(let j=0;j<=count;j++){
      vec.copy(p);vec.y+=T.MathUtils.lerp(low,high,j/count)
      const hit=this.world.contact(vec,r)
      if(hit){this.hit=hit;return false}
    }
    return true
  }
  // Search a small spiral for level, unobstructed ground when leaving a vehicle or flying.
  find(x:number,z:number,ceiling:number,radius=3,expected?:number){
    for(let i=0;i<=Math.ceil((radius/.244)**2);i++){
      const d=Math.sqrt(i)*.244
      const a=x+Math.cos(i*2.4)*d,b=z+Math.sin(i*2.4)*d
      const {height,material}=this.world.surface(a,b,ceiling,false,n)
      if(material==='Water'||!Number.isFinite(height)||Math.abs(n.y)<.72||
         (expected!==undefined&&Math.abs(expected-height)>.259))continue
      if(/leaves|twig|bark|枝|梢|rail|护栏|叶片|saddle|rubber|rim|steel/i.test(material))continue
      const here=point.set(a,height,b)
      if(!this.canStand(here))continue
      let safe=true
      for(const [dx,dz] of [[.165,0],[-.165,0],[0,.165],[0,-.165]]){
        if(Math.abs(this.world.ground(a+dx,b+dz,height+.239)-height)>.238){safe=false;break}
      }
      if(safe)return here.clone()
    }
  }
  place(p:T.Vector3){
    this.stopJump()
    this.p.copy(p)
    this.surface=this.world.surface(p.x,p.z,p.y+.107).material
    this.hit=undefined
  }
  stopJump(){
    this.grounded=true
    this.verticalVelocity=this.landing=0
  }
  // Only the manual walking path enters this solver. Other modes still use
  // advance(), with their own step and clearance limits.
  walk(dt:number,dx:number,dz:number,jump:boolean){
    if(!(dt>0&&Number.isFinite(dt)))return
    if(jump&&this.grounded){
      this.previousGround.copy(this.p)
      this.grounded=false
      this.verticalVelocity=Math.sqrt(2*9.81*.34)
    }
    this.landing=Math.max(0,this.landing-dt/.17)
    if(this.grounded){
      if(!dx&&!dz)return
      if(this.advance(dx,dz)||this.hit)return
      // A clear ledge just above normal step height can be walked down.
      const {p}=this
      const d=Math.min(1,.08/Math.hypot(dx,dz))
      const edge=this.trial.set(p.x+dx*d,p.y,p.z+dz*d)
      const below=this.world.surface(edge.x,edge.z,p.y+.02,false,n)
      if(below.material==='Water'||Math.abs(n.y)<.72||p.y-below.height<.255||
        p.y-below.height>1.04||!this.canStand(edge))return
      this.previousGround.copy(p)
      this.grounded=false
      p.copy(edge)
      return
    }
    this.hit=undefined
    const count=Math.ceil(dt*90),h=dt/count
    for(let i=0;i<count;i++){
      if(this.grounded){
        this.advance(dx*(count-i)/count,dz*(count-i)/count)
        break
      }
      const {p}=this
      const next=this.trial.set(p.x+dx/count,p.y,p.z+dz/count)
      // A new column must be clear at our current height and have a valid
      // landing surface on this level. A bridge above us never becomes floor.
      const test=this.world.surface(next.x,next.z,p.y+.026,false,n)
      if(test.height>=this.previousGround.y-1.04&&test.material!=='Water'&&
        Math.abs(n.y)>.718&&this.canStand(next)){
        p.x=next.x;p.z=next.z
      }
      const y=p.y+h*(this.verticalVelocity-4.905*h)
      this.verticalVelocity-=9.81*h
      const ground=this.world.surface(p.x,p.z,p.y+.026)
      next.copy(p)
      next.y=Math.max(y,ground.height)
      if(!this.canStand(next)){
        if(this.verticalVelocity>0){this.verticalVelocity=0;continue}
        // Landing against a ledge with no capsule clearance. Use the last
        // confirmed support rather than falling through the collision mesh.
        this.place(this.previousGround)
        break
      }
      p.y=next.y
      if(y<=ground.height&&this.verticalVelocity<=0){
        this.stopJump()
        this.surface=ground.material
        this.landing=1
      }
    }
  }
  floor(x:number,z:number){
    const hit=this.world.surface(x,z,this.p.y+.223)
    const dy=hit.height-this.p.y
    return hit.material==='Water'||Math.abs(dy)>.224?0:dy
  }
  canopyClear(){
    const q=point.copy(this.p)
    q.y+=2.019
    return !this.world.blocked(q,.24)
  }
  private tryStep(dx:number,dz:number,ride:boolean,yaw:number){
    const p=this.p,x=p.x+dx,z=p.z+dz
    const rise=ride?.142:.224
    const {height,material}=this.world.surface(x,z,p.y+rise,false,n)
    if(!Number.isFinite(height)||material==='Water'||height<p.y-(ride?.17:.255)||Math.abs(n.y)<(ride?.898:.718))return false
    if(ride&&/board|木|timber/.test(material))return false
    const dest=this.trial.set(x,height,z)
    if(!this.canStand(dest,ride?1.836:HEIGHT,ride?.254:.219))return false
    if(ride){
      heading.set(-Math.sin(yaw),0,-Math.cos(yaw))
      for(const offset of [-.597,.597]){
        point.copy(dest).addScaledVector(heading,offset)
        const h=this.world.surface(point.x,point.z,dest.y+.201)
        if(Math.abs(h.height-dest.y)>.19||h.material==='Water')return false
        point.y=h.height
        if(!this.canStand(point,1.324,.253))return false
      }
    }
    p.copy(dest);this.surface=material
    return true
  }
  private contact(){return this.hit}
  advance(x:number,z:number,ride=false,yaw=0){
    this.hit=undefined
    const count=Math.max(1,Math.ceil(Math.hypot(x,z)/.115))
    const a=x/count,b=z/count
    for(let i=0;i<count;i++){
      if(this.tryStep(a,b,ride,yaw))continue
      if(ride)return false
      // Slide along a tree pit or a wall without cutting diagonally through it.
      const collision:Hit|undefined=this.contact()
      if(collision){
        const n=collision.normal,d=a*n.x+b*n.z
        if(d<0&&Math.hypot(a-n.x*d,b-n.z*d)>.0008&&this.tryStep(a-n.x*d,b-n.z*d,false,yaw))continue
      }
      if(Math.abs(a)>.0001&&this.tryStep(a,0,false,yaw))continue
      if(Math.abs(b)>.0001&&this.tryStep(0,b,false,yaw))continue
      return false
    }
    return true
  }
}
