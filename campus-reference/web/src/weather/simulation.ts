// Time advances in campus hours. Rain, water retention and lightning use real seconds.
export const conditions={sun:'晴天',cloud:'多云',overcast:'阴天',drizzle:'小雨',rain:'大雨',storm:'雷暴',after:'雨后'}
export type Weather=keyof typeof conditions
const phases={dawn:6,day:13,dusk:18.5,night:21}
const next:Record<Weather,Weather[]>={
  sun:['cloud'],cloud:['sun','overcast','overcast'],overcast:['cloud','drizzle','drizzle'],
  drizzle:['after','rain','rain'],rain:['storm','drizzle','after'],storm:['rain','after'],after:['cloud','sun']
}
// Cloud cover, rainfall, wind, fog density increment and storm fraction. Visual estimates.
const fronts:Record<Weather,readonly number[]>={
  sun:[0,0,.06,0,0],cloud:[.747,0,.12,.00043,0],overcast:[.92,0,.16,.00072,0],
  drizzle:[.94,.23,.19,.0014,0],rain:[.954,.71,.36,.00296,0],
  storm:[1,1,1,.00526,1],after:[.64,0,.13,.00112,0]
}
export function randomStream(seed:number){
  let s=seed>>>0
  return ()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}
}

const tick=1/30
export class Climate {
  seed:number
  animate:boolean
  autoWeather:boolean
  daySeconds:number
  hour:number
  private target:Weather
  private from:readonly number[]
  private dwell=0
  private age=0
  private duration=0
  private remainder=0
  private frontsRandom:()=>number
  private lightningRandom:()=>number
  private delay=3.4
  private boom=0
  readonly strike={id:0,remaining:0,angle:0,rotation:0}
  thunder=0
  wetness=0
  puddleDepth=0
  cloud=0
  rainRate=0
  wind=0
  fog=0
  storm=0
  night=0
  glow=0
  cover=false
  drops=0

  constructor(params=new URLSearchParams()){
    const time=params.get('time')||'day'
    const h=Object.hasOwn(phases,time)?phases[time as keyof typeof phases]:Number(time)
    this.hour=h>=0&&h<24?h:13
    const fixed=['pose','video','film','route','east','west','walk','photo','replay'].some(key=>params.has(key))
    this.animate=!fixed&&!params.has('time')
    const day=Number(params.get('daySeconds'))
    this.daySeconds=day>=300&&day<=86400?day:1200
    const name=params.get('weather')||params.get('sky')||''
    this.autoWeather=!fixed&&!params.has('weather')&&!params.has('sky')
    this.target=Object.hasOwn(conditions,name)?name as Weather:params.has('video')?'cloud':'sun'
    this.seed=Number(params.get('seed')??18871)>>>0
    this.frontsRandom=randomStream(this.seed)
    this.lightningRandom=randomStream(this.seed^0x74553)
    this.from=fronts[this.target]
    this.dwell=1+this.frontsRandom()*3
    this.sample(1)
    // A fixed rain capture starts with a pre-wetted road.
    this.wetness=this.target==='after'?.88:Math.sqrt(this.rainRate)
    this.puddleDepth=this.target==='after'?.56:this.rainRate*.82
  }
  get time(){
    const mins=Math.round(this.hour*60)%1440
    return String(Math.floor(mins/60)).padStart(2,'0')+':'+String(mins%60).padStart(2,'0')
  }
  get wet(){return this.rainRate>0}
  get weather(){return this.target}
  set weather(w:Weather){
    if(!Object.hasOwn(fronts,w))return
    this.autoWeather=false
    this.target=w
    this.age=this.duration=0
    this.dwell=1+this.frontsRandom()*3
    this.sample(1)
    if(w==='after'){
      this.wetness=Math.max(this.wetness,.88)
      this.puddleDepth=Math.max(this.puddleDepth,.56)
    }
    if(w!=='storm')this.resetStrike()
  }
  private sample(t:number){
    const b=fronts[this.target]
    const blend=(i:number)=>this.from[i]*(1-t)+b[i]*t
    this.cloud=blend(0);this.rainRate=blend(1);this.wind=blend(2)
    this.fog=blend(3);this.storm=blend(4)
  }
  private advanceFront(dt:number,rate:number){
    if(this.age<this.duration){
      const seconds=Math.min(dt,this.duration-this.age)
      this.age+=seconds
      const t=this.age/this.duration
      this.sample(t*t*(3-2*t))
      dt-=seconds
    }
    this.dwell-=dt*rate
    if(this.dwell<=0){
      const choices=next[this.target]
      this.from=fronts[this.target]
      this.target=choices[Math.floor(this.frontsRandom()*choices.length)]
      this.age=-this.dwell/rate
      this.duration=15+30*this.frontsRandom()
      this.dwell=1+3*this.frontsRandom()
    }
  }
  private resetStrike(){
    this.delay=3.4;this.strike.remaining=this.boom=0
  }
  private advanceStrike(){
    if(this.storm<.5){this.resetStrike();return}
    this.delay-=tick
    this.strike.remaining=Math.max(0,this.strike.remaining-tick)
    if(this.delay<=0){
      this.delay+=8.15+this.lightningRandom()*14.16
      this.strike.id++
      this.strike.remaining=.72
      this.strike.angle=this.lightningRandom()*.88-.44
      this.strike.rotation=this.lightningRandom()*.67
      this.boom=1.24+this.lightningRandom()*1.7
    }
    if(this.boom>0){this.boom-=tick;if(this.boom<=0)this.thunder++}
  }
  advance(dt:number){
    if(!Number.isFinite(dt)||dt<=0)return
    const rate=Number.isFinite(this.daySeconds)&&this.daySeconds>=300?24/this.daySeconds:0
    if(this.animate)this.hour=(this.hour+dt*rate)%24
    // Fixed ticks keep weather histories identical across different render rates.
    this.remainder+=dt
    while(this.remainder+1e-10>=tick){
      this.remainder-=tick
      if(this.autoWeather&&rate>0)this.advanceFront(tick,rate)
      this.advanceStrike()
      const dry=(1-.55*this.cloud)*.009
      this.wetness=Math.min(1,Math.max(0,this.wetness+tick*(this.rainRate*.21-dry)))
      const runoff=.03*this.puddleDepth+.005
      this.puddleDepth=Math.min(this.wetness,Math.max(0,
        this.puddleDepth+tick*(this.rainRate*Math.max(0,this.wetness-.6)*.106-runoff)))
    }
  }
}
