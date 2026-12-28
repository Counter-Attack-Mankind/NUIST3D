import {MathUtils, Vector3} from 'three'

type Lamp={p:Vector3,kind:number}
type Slot={id:number,blend:number,weight:number}

// Sticky two-source pool. Keep each fixture stationary until its outgoing weight
// has reached zero. Point lights and their wet reflections consume the same slots.
export class LampPair {
  readonly slots:Slot[]=[{id:-1,blend:0,weight:0},{id:-1,blend:0,weight:0}]
  private last=new Vector3(Infinity,0,0)

  select(lamps:Lamp[],eye:Vector3,seconds:number){
    const reset=this.last.distanceToSquared(eye)>100
    this.last.copy(eye)
    const [a,b]=this.slots
    let first=-1,second=-1,one=Infinity,two=Infinity
    for(let id=0;id<lamps.length;id++){
      const d=lamps[id].p.distanceToSquared(eye)
      if(d>=22**2)continue
      const held=!reset&&(a.id===id||b.id===id)
      const score=held?d*.85**2:d
      if(score<one){two=one;second=first;one=score;first=id}
      else if(score<two){two=score;second=id}
    }
    const step=MathUtils.clamp(seconds,0,.1)/.225
    for(const slot of this.slots){
      if(reset){slot.id=-1;slot.blend=0}
      if(slot.id!==first&&slot.id!==second){
        slot.blend=Math.max(0,slot.blend-step)
        if(slot.blend===0)slot.id=-1
      }else if(slot.id>=0)slot.blend=Math.min(1,slot.blend+step)
    }
    for(const slot of this.slots){
      if(slot.id<0){
        slot.id=first!==a.id&&first!==b.id?first:second!==a.id&&second!==b.id?second:-1
        slot.blend=slot.id<0?0:reset?1:0
      }
      slot.weight=slot.id<0?0:MathUtils.smoothstep(slot.blend,0,1)*
        (1-MathUtils.smoothstep(lamps[slot.id].p.distanceTo(eye),11,22))
    }
    return this.slots
  }
}
