import {MathUtils,Vector3} from 'three'
import {climate} from './weather'

type Surface='wood'|'paving'|'grass'
export class Ambience{
  private ctx?:AudioContext
  private master?:GainNode
  private noise?:AudioBuffer
  private layers=new Map<string,GainNode>()
  private player=new Audio()
  private local=''
  private thunder=0
  private bird=2.9
  private insect=1.1
  private steps=0
  private active=false
  private playingFile=false
  music=true
  ambient=true
  volume=.46
  private track=new URL(import.meta.env.BASE_URL+'dusk.mp3',location.href).href
  constructor(){
    this.player.loop=true
    this.player.preload='none'
    this.player.addEventListener('ended',()=>{
      if(!this.playingFile)return
      this.playingFile=false
      this.choose()
    })
    window.addEventListener('pagehide',()=>this.run(false))
  }
  get hasFile(){return !!this.local}
  get fileMode(){return this.playingFile}
  load(file?:File,guitar=false){
    if(this.local)URL.revokeObjectURL(this.local)
    this.local=file?URL.createObjectURL(file):''
    if(this.playingFile||guitar)this.playLocal(guitar)
  }
  playLocal(enable:boolean){
    this.playingFile=enable&&!!this.local
    this.choose()
  }
  private choose(){
    const url=this.playingFile?this.local:this.track
    if(this.player.src!==url){
      this.player.src=url
      this.player.loop=!this.playingFile
    }
    this.player.volume=this.volume*(this.playingFile?.93:.57)
    if(this.active&&(this.music||this.playingFile)&&this.volume>0){
      void this.player.play().catch(()=>{ /* A later tap can unlock playback. */ })
    }else this.player.pause()
  }
  private init(){
    if(!window.AudioContext||this.ctx)return
    const ctx=this.ctx=new AudioContext()
    this.master=ctx.createGain()
    this.master.connect(ctx.destination)
    this.master.gain.value=0
    const noise=this.noise=ctx.createBuffer(2,Math.ceil(ctx.sampleRate*5.67),ctx.sampleRate)
    for(let c=0;c<2;c++){
      const data=noise.getChannelData(c)
      for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1
    }
    const layers:[string,BiquadFilterType,number,number][]=[
      ['wind','lowpass',398,.53],['lake','bandpass',855,.64],['drizzle','highpass',3250,.748],
      ['rain','lowpass',1364,.61],['umbrella','bandpass',493,2.4],['tyre','bandpass',966,1.85]]
    for(const [label,type,hz,Q]of layers){
      const src=ctx.createBufferSource()
      src.buffer=noise;src.loop=true
      const filter=ctx.createBiquadFilter(),gain=ctx.createGain()
      gain.gain.value=0;filter.type=type;filter.frequency.value=hz;filter.Q.value=Q
      src.connect(filter).connect(gain).connect(this.master)
      this.layers.set(label,gain)
      src.start(0,Math.random()*5)
    }
  }
  run(active:boolean){
    this.active=active
    if(active)this.init()
    if(this.ctx){
      if(active)void this.ctx.resume().catch(()=>{})
      else void this.ctx.suspend().catch(()=>{})
      this.master!.gain.setTargetAtTime(this.ambient?this.volume:0,this.ctx.currentTime,.042)
    }
    this.choose()
  }
  private ring(f:number,end:number,time:number,amp:number,lag=0){
    const c=this.ctx!,o=c.createOscillator(),g=c.createGain()
    const t=c.currentTime+lag
    o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(end,t+time)
    g.gain.setValueAtTime(.00001,t)
    g.gain.exponentialRampToValueAtTime(amp,t+Math.min(.017,time*.18))
    g.gain.exponentialRampToValueAtTime(.00001,t+time)
    o.connect(g).connect(this.master!)
    o.start(t);o.stop(t+time+.005)
  }
  private burst(freq:number,duration:number,volume:number,lag=0){
    const c=this.ctx!,s=c.createBufferSource(),gain=c.createGain(),b=c.createBiquadFilter()
    s.buffer=this.noise!;s.loop=true
    const t=c.currentTime+lag
    b.type='lowpass';b.frequency.setValueAtTime(freq,t);b.frequency.exponentialRampToValueAtTime(freq*.34,t+duration)
    b.Q.value=.97
    gain.gain.setValueAtTime(0,t);gain.gain.linearRampToValueAtTime(volume,t+Math.min(.094,duration*.092))
    gain.gain.exponentialRampToValueAtTime(.00001,t+duration)
    s.connect(b).connect(gain).connect(this.master!)
    s.start(t,Math.random()*3);s.stop(t+duration+.01)
  }
  bell(){
    if(!this.ctx)return
    for(const offset of [0,.145]){
      this.ring(1389,1387,.94,.092,offset)
      this.ring(2998,2992,.76,.035,offset)
      this.ring(5817,5790,.17,.007,offset)
    }
  }
  tick(dt:number,p:Vector3,speed:number,ground:string,walking:boolean,riding:boolean,umbrella:number|boolean=false){
    if(!this.active||!this.ctx||!this.ambient||!this.volume)return
    const t=this.ctx.currentTime,{wet,rainRate,wetness,wind}=climate
    const guard=MathUtils.clamp(Number(umbrella),0,1)
    const exposed=climate.cover?.17:1
    const edge=Math.min(Math.hypot((p.x+556)*.92,(p.z-298)*.47),Math.hypot(p.x+615,p.z-88))
    const water=(1-MathUtils.smoothstep(edge,16,58))*exposed
    const set=(k:string,v:number)=>this.layers.get(k)!.gain.setTargetAtTime(v,t,.26)
    set('wind',(.114+.039*Math.sin(t*.533)+wind*.14)*exposed)
    set('lake',water*(.025+.007*Math.sin(t*2.14)+.005*Math.sin(t*4.33)))
    set('rain',rainRate*.307*exposed)
    set('drizzle',rainRate*.071*exposed*(1-guard*.33))
    set('umbrella',climate.cover?0:rainRate*guard*.117)
    set('tyre',riding?Math.min(.065,speed*.008)* (1+wetness*.47):0)
    if(climate.thunder!==this.thunder){
      this.thunder=climate.thunder
      this.burst(358,1.12,1.23)
      this.burst(146,4.36,2.31,.08)
      this.burst(95,5.16,1.878,.53)
    }
    if(guard&&wet&&!climate.cover&&Math.random()<dt*13*rainRate*guard)
      this.burst(1493,.056,(.034+Math.random()*.092)*guard)
    if(!wet&&!climate.cover){
      this.bird-=dt;this.insect-=dt
      if(climate.night<.29&&this.bird<0){
        this.bird=5+Math.random()*8
        const hz=2030+Math.random()*1022
        for(let i=0;i<3;i++)this.ring(hz*(1+.202*Math.random()),hz*(.77+.2*Math.random()),.184,.013,i*.202)
      }
      if(climate.night>.35&&this.insect<0){
        this.insect=.69+Math.random()*1.87
        for(let j=0;j<5;j++)this.ring(4472,4345,.094,.0041,j*.071)
      }
    }
    if(walking&&speed>.18){
      this.steps+=speed*dt
      if(this.steps>.712){
        this.steps%=.712
        const surface:Surface=/board|木|timber/.test(ground)?'wood':/Grass|草/.test(ground)?'grass':'paving'
        this.burst(surface==='grass'?2656:674,.176,surface==='grass'?.09:.184)
        this.burst(1933+2167*wetness,.172,.028+.023*wetness,.024)
        if(surface==='wood')this.ring(163+Math.random()*21,87,.191,.05)
      }
    }
  }
}
