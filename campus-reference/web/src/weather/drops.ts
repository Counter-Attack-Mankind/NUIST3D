import * as T from 'three'
import type {World} from '../world'

// World-anchored 2 m cells. Update four per frame to bound BVH work near large buildings.
export function rainHeights(){
  const samples=new Float32Array(64).fill(-200)
  const texture=new T.DataTexture(samples,8,8,T.RedFormat,T.FloatType)
  texture.needsUpdate=true
  const cellsX=new Int32Array(64).fill(-1e6),cellsZ=new Int32Array(64)
  let cursor=0,lastX=-1e6,lastZ=-1e6
  function update(p:T.Vector3,world:World){
    const cx=Math.floor(p.x/2),cz=Math.floor(p.z/2)
    if(Math.abs(cx-lastX)>=8||Math.abs(cz-lastZ)>=8){
      samples.fill(-200);cellsX.fill(-1e6)
    }
    lastX=cx;lastZ=cz
    let updates=0
    for(let i=0;i<64&&updates<4;i++){
      const n=cursor++%64
      const x=cx+(n%8)-4,z=cz+Math.floor(n/8)-4
      const slot=(x&7)+8*(z&7)
      if(cellsX[slot]===x&&cellsZ[slot]===z)continue
      cellsX[slot]=x;cellsZ[slot]=z
      const y=world.ground(2*x+1,2*z+1,200)
      samples[slot]=Number.isFinite(y)?y:-200
      updates++
    }
    if(updates)texture.needsUpdate=true
  }
  return {texture,update}
}

// One approaching streak and two short splash segments per impact.
// The shader and this geometry share one landing coordinate and lifetime.
export function localRain(scene:T.Scene,impacts:T.Vector4[],random:()=>number){
  const active=impacts.map(()=>({age:1,x:0,y:0,z:0,wind:0,strength:0}))
  const g=new T.BufferGeometry(),coords=new Float32Array(active.length*18)
  const pos=new T.BufferAttribute(coords,3).setUsage(T.DynamicDrawUsage)
  g.setAttribute('position',pos)
  const lines=new T.LineSegments(g,new T.LineBasicMaterial({
    color:0xd2e6f6,transparent:true,opacity:.37,depthWrite:false
  }))
  lines.frustumCulled=false
  lines.renderOrder=10
  scene.add(lines)
  const normal=new T.Vector3(0,1,0),up=new T.Vector3(0,1,0),from=new T.Vector3()
  let cursor=0,until=0
  const fall=.19,life=.51
  return function step(dt:number,p:T.Vector3,world:World,rate:number,wind:number,guard:number){
    for(const d of active)d.age+=dt
    if(rate>0&&dt>0){
      until-=dt*rate
      while(until<=0){
        const angle=2*Math.PI*random(),radius=.95+random()*5.9
        const x=p.x+Math.cos(angle)*radius,z=p.z+Math.sin(angle)*radius
        const {height:y,material}=world.surface(x,z,p.y+1,false,normal)
        const strength=.58+random()*.42
        if(Number.isFinite(y)&&Math.abs(y-p.y)<8&&normal.y>.92&&material!=='Water'&&
          !world.occluded(from.set(x,y+.05,z),up,24)){
          const d=active[cursor++%active.length]
          Object.assign(d,{age:-until/rate-fall,x,y,z,wind:.119+.22*wind,strength})
        }
        until+=.09+.045*random()
      }
    }else if(rate<=0)until=0
    let n=0
    for(let i=0;i<active.length;i++){
      const d=active[i],{x,y,z,age}=d
      const event=impacts[i]
      event.w=0
      if(age>=life)continue
      if(age<0){
        if(rate<=0||Math.hypot(p.x-x,p.z-z)<.8*guard){d.age=1;continue}
        const h=-age*14
        pos.setXYZ(n++,x-h*d.wind,y+h,z-h*.03)
        pos.setXYZ(n++,x-(h+.18)*d.wind,y+h+.18,z-(h+.18)*.03)
      }else{
        event.set(x,z,age/life,d.strength)
        if(age<.12){
          const t=age/.12,h=.18*t*(1-t)
          for(const sign of [-1,1]){
            pos.setXYZ(n++,x+sign*.064*t,y+h+.005,z+.025*t)
            pos.setXYZ(n++,x+sign*.052*t,y+.68*h+.005,z+.021*t)
          }
        }
      }
    }
    lines.visible=n>0
    g.setDrawRange(0,n)
    if(n)pos.needsUpdate=true
  }
}
