import * as T from 'three'
import type {World,Hit} from '../world'

export const HEIGHT=1.73
export const EYES=1.614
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
    this.p.copy(p)
    this.surface=this.world.surface(p.x,p.z,p.y+.107).material
    this.hit=undefined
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
