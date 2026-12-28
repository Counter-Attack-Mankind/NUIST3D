import * as T from 'three'
import {cfg,type Flight} from '../flight'
import {climate,conditions,type Weather} from './weather'
import {Explorer,type Position} from './walk'
import {places,type Place} from './path'
import {Ambience} from './audio'

const el=(id:string)=>document.getElementById(id)!
const input=(id:string)=>el(id) as HTMLInputElement
const checked=(id:string)=>input(id).checked
const list=(s:string)=>[...document.querySelectorAll<HTMLButtonElement>(s)]
export const handheld=matchMedia('(pointer: coarse)').matches||navigator.maxTouchPoints>1&&innerWidth<1100
export const compact=import.meta.env.VITE_LITE==='1'
let timer=0
export function message(s:string){
  const box=el('notice')
  box.textContent=s;box.hidden=false
  clearTimeout(timer)
  timer=window.setTimeout(()=>box.hidden=true,3320)
}

export function controls(f:Flight,walk:Explorer,audio:Ambience,canvas:HTMLCanvasElement,keys:Set<string>,act:(s:string)=>void,preview:()=>void){
  const params=new URLSearchParams(location.search)
  const modes=list('[data-mode]'),skies=list('[data-sky]')
  const hud=el('hud'),letter=el('words'),start=el('start') as HTMLButtonElement
  const leg=input('leg'),spot=input('spot')
  const stick=el('stick'),thumb=stick.firstElementChild as HTMLElement
  let mode:Position='drone',loaded=false
  let active=false,hasStarted=false,wasPlaying=false
  let mx=0,my=0,joy=-1,view=-1,ox=0,oy=0
  let touch=handheld
  document.body.classList.toggle('touch',touch)
  function settings(){
    const quality=el('quality') as HTMLSelectElement
    el('settingsTag').textContent=quality.selectedOptions[0].text
    input('friend').disabled=mode!=='foot'
    el('state').textContent=mode==='drone'?'自由飞行':mode==='foot'?'身高 1.73 m':mode===walk.mode&&!spot.value?'继续骑行':'前往最近的停车点'
    for(const b of modes)b.setAttribute('aria-pressed',String(b.dataset.mode===mode))
    if(!loaded)return
    start.textContent=leg.value?'开始漫步':hasStarted&&mode===walk.mode&&!spot.value?'继续探索':
      mode==='drone'?'开始飞行':mode==='foot'?'开始步行':'找到车辆并骑行'
  }
  const dayLength=el('dayLength') as HTMLSelectElement
  function environment(){
    const day=String(climate.daySeconds)
    if(!Array.from(dayLength.options).some(o=>o.value===day)){
      dayLength.add(new Option((climate.daySeconds/60).toFixed(1)+' 分钟',day))
    }
    dayLength.value=day
    el('autoWeather').setAttribute('aria-pressed',String(climate.autoWeather))
    el('hour').textContent=climate.time
    input('clock').value=String(climate.hour)
    el('cycle').setAttribute('aria-pressed',String(climate.animate))
    for(const b of skies)b.setAttribute('aria-pressed',String(b.dataset.sky===climate.weather))
    el('skyLabel').textContent=climate.time+'　'+conditions[climate.weather]
    const card=el('hour').parentElement!.parentElement!
    card.style.background=climate.hour<5||climate.hour>19.4?'linear-gradient(125deg,#202c48,#293755 52%,#3c3e61)':
      Math.abs(climate.hour-18.43)<1.7||Math.abs(climate.hour-6.06)<1.5?
        'linear-gradient(125deg,#493d58,#955d64 56%,#97623b)':'linear-gradient(125deg,#204657,#285769 58%,#416779)'
  }
  const update=()=>{environment();preview()}
  for(const b of modes)b.onclick=()=>{
    mode=b.dataset.mode as Position
    if(mode!=='foot')leg.value=''
    settings()
  }
  for(const b of skies)b.onclick=()=>{climate.weather=b.dataset.sky as Weather;update()}
  for(const b of list('[data-hour]'))b.onclick=()=>{climate.hour=Number(b.dataset.hour);climate.animate=false;update()}
  input('clock').oninput=()=>{climate.hour=Number(input('clock').value);climate.animate=false;update()}
  dayLength.onchange=()=>{climate.daySeconds=Number(dayLength.value);climate.animate=true;update()}
  el('autoWeather').onclick=()=>{climate.autoWeather=!climate.autoWeather;update()}
  el('cycle').onclick=()=>{climate.animate=!climate.animate;update()}
  el('quality').addEventListener('change',settings)
  spot.onchange=()=>{
    leg.value=''
    if(spot.value&&mode==='drone')mode='foot'
    settings()
  }
  leg.onchange=()=>{
    if(leg.value){
      mode='foot';spot.value=leg.value==='first'?'start':'meet'
      input('friend').checked=leg.value==='second'
    }
    settings()
  }
  const song=input('song')
  function selectFile(){
    const file=song.files?.[0]
    audio.load(file,walk.guitar)
    el('clearSong').hidden=!file
  }
  song.onchange=selectFile
  el('clearSong').onclick=()=>{song.value='';selectFile()}
  function note(){
    const text=input('letter').value.trim()
    if(!text){message('在暂停面板的「结伴漫步」中写下留言');return}
    el('notice').hidden=true
    letter.textContent=text
    letter.hidden=!letter.hidden
  }
  function commit(){
    const newPlace=spot.value as Place
    if(letter.textContent!==input('letter').value.trim())letter.hidden=true
    if(leg.value){
      if(!walk.start(leg.value as 'first'|'second'))return false
    }else{
      if(newPlace){
        if(!walk.visit(newPlace))return false
        if(mode==='drone'){
          walk.fly();f.p.y+=cfg.height;f.pitch=-.42
          while(f.world.blocked(f.p)&&f.p.y<cfg.max)f.p.y++
        }
      }
      if(mode!==walk.mode){
        if(mode==='drone')walk.fly()
        if(mode==='foot'){
          if(walk.riding&&!walk.dismount())return false
          if(!walk.active&&!walk.land())return false
        }
        if(mode==='bike'||mode==='scooter'){
          if(walk.riding&&!walk.dismount())return false
          if(!walk.mount(mode,true))return false
        }
      }
      if(mode==='foot'&&checked('friend')!==walk.together)walk.invite(checked('friend'))
    }
    audio.ambient=checked('natural');audio.music=checked('music');audio.volume=Number(input('volume').value)
    spot.value='';leg.value=''
    audio.run(true)
    hasStarted=true
    return true
  }
  function resetThumb(){
    mx=my=0;joy=-1;thumb.style.transform=''
  }
  function show(on:boolean){
    active=on
    hud.hidden=!on
    el('openHudMap').hidden=!on||!touch
    document.body.classList.toggle('running',on)
    if(!on){
      el('notice').hidden=true
      view=-1;resetThumb()
      mode=walk.mode
      input('friend').checked=walk.together
      audio.run(false)
      settings();environment()
    }
  }
  function joystick(e:PointerEvent){
    if(joy!==e.pointerId)return
    const r=stick.getBoundingClientRect()
    const x=(e.clientX-r.left-r.width/2)/(r.width*.381),y=(e.clientY-r.top-r.height/2)/(r.width*.381)
    const l=Math.max(1,Math.hypot(x,y))
    mx=x/l;my=-y/l
    if(Math.abs(mx)<.086)mx=0
    if(Math.abs(my)<.086)my=0
    thumb.style.transform='translate('+mx*92+'%,'+-my*92+'%)'
  }
  stick.onpointerdown=e=>{
    if(joy!==-1)return
    joy=e.pointerId;stick.setPointerCapture(joy);joystick(e)
  }
  stick.onpointermove=joystick
  stick.onlostpointercapture=e=>{if(joy===e.pointerId)resetThumb()}
  function look(x:number,y:number,scale=1){
    if(!active)return
    const s=Number(input('sense').value)*cfg.sensitivity*scale
    if(x||y){f.roll=0;walk.look()}
    f.yaw-=x*s
    f.pitch=T.MathUtils.clamp(f.pitch-y*s,-cfg.limit,cfg.limit)
  }
  canvas.onpointerdown=e=>{
    if(!active||!touch||view!==-1)return
    view=e.pointerId;ox=e.clientX;oy=e.clientY
    canvas.setPointerCapture(view)
  }
  canvas.onpointermove=e=>{
    if(view===e.pointerId){
      look(e.clientX-ox,e.clientY-oy,Math.min(3.7,1410/Math.min(innerWidth,innerHeight)))
      ox=e.clientX;oy=e.clientY
    }
  }
  canvas.onlostpointercapture=e=>{if(view===e.pointerId)view=-1}
  const binding:Record<string,string>={viewBtn:'KeyC',switchBtn:'Tab',rideBtn:'KeyE',umbrellaBtn:'KeyU',guideBtn:'KeyG'}
  for(const [key,code]of Object.entries(binding))el(key).onclick=()=>act(key==='guideBtn'&&walk.guitar?'KeyH':code)
  for(const [id,key]of [['upBtn','Space'],['downBtn','ShiftLeft'],['actionBtn','ShiftLeft']]){
    const b=el(id)
    let held=''
    b.onpointerdown=e=>{
      if(id==='actionBtn'&&walk.guitar){act('KeyJ');return}
      if(id==='upBtn'&&walk.active){act('Space');return}
      held=id==='actionBtn'&&walk.riding?'Space':key
      b.setPointerCapture(e.pointerId)
      keys.add(held)
    }
    b.onlostpointercapture=()=>keys.delete(held)
  }
  function status(){
    const {active:walking,riding,guitar}=walk
    if(!walking||riding||(wasPlaying&&!guitar))letter.hidden=true
    wasPlaying=guitar
    el('switchBtn').textContent=walking?'无人机':'步行'
    el('upBtn').hidden=walking&&(riding||guitar||walk.guiding)
    el('upBtn').textContent=walking?'跳跃':'升高'
    el('downBtn').hidden=walking
    el('rideBtn').hidden=!walking||guitar
    el('umbrellaBtn').hidden=!walking||riding||guitar
    el('guideBtn').hidden=!walking||riding
    el('actionBtn').hidden=!walking
    el('umbrellaBtn').textContent=walk.umbrella?'收伞':'撑伞'
    el('rideBtn').textContent=riding?'停车':'骑车'
    el('actionBtn').textContent=riding?'刹车':guitar?'收琴':'跑步'
    el('guideBtn').textContent=guitar?'留言':walk.guideLabel
    const focus=el('focus')
    focus.textContent=walk.directions;focus.hidden=!focus.textContent
    el('prompt').textContent=riding?'E 停车　空格 刹车　F 车铃':
      guitar?'H 留言　J 收起吉他':walking?
        (walk.fleet.closest(walk.p)?'E 骑车　':'')+'G '+walk.guideLabel+'　空格 跳跃　J 吉他　U 雨伞　Tab 飞行':'Tab 步行　C 视角　L 降落'
    el('skyLabel').textContent=climate.time+'　'+conditions[climate.weather]
  }
  function ready(){
    loaded=true
    if(Object.hasOwn(places,params.get('place')||'')){spot.value=params.get('place')!;mode='foot'}
    if(modes.some(b=>b.dataset.mode===params.get('mode')))mode=params.get('mode') as Position
    if(['first','second'].includes(params.get('stroll')!)){
      leg.value=params.get('stroll')!
      leg.dispatchEvent(new Event('change'))
      ;(el('journey') as HTMLDetailsElement).open=true
    }
    settings();environment()
    document.body.classList.remove('loading')
  }
  return {get touch(){return touch},get position(){return mode},get changed(){return !!(leg.value||spot.value)||mode!==walk.mode},
    located(){
      spot.value=leg.value=''
      if(mode!=='foot')input('friend').checked=false
      settings()
    },
    mouse:look,show,commit,status,ready,note,axes:()=>[mx,my],fallback(){touch=true;document.body.classList.add('touch')}}
}
