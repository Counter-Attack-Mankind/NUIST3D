import {navigation} from './navigation'
import {MathUtils} from 'three'
import {Flight,cfg} from './flight'
import {campus} from './campus'
import {graphics} from './render'
import east from './east.json'
import west from './west.json'

const el=(id:string)=>document.getElementById(id)!
const title=el('title'),start=el('start') as HTMLButtonElement
const panel=document.querySelector('main')!,bar=document.querySelector('progress')!
const value=(id:string)=>Number((el(id) as HTMLInputElement).value)
async function init(){
  const {renderer,scene,draw,quality}=graphics()
  const {root,world}=await campus(n=>{
    bar.value=n
    title.textContent=n>=1?'正在准备场景':'载入校园 '+Math.round(n*100)+'%'
  })
  scene.add(root)
  const f=new Flight(world)
  const keys=new Set<string>()
  let running=false,third=false,dirty=true
  const params=new URLSearchParams(location.search)
  const views=params.has('west')?west:east
  const anchor=params.get('west')??params.get('east')
  let view=views.findIndex(v=>v.id===anchor)
  function visit(delta:number){
    view=(view+delta+views.length)%views.length
    const [x,y,z,yaw,pitch]=views[view].pose
    keys.clear()
    f.reset()
    f.p.set(x,y,z)
    f.yaw=yaw
    f.pitch=pitch
    third=false
    dirty=true
  }
  if(view>=0){
    visit(0)
    panel.querySelector('p')?.prepend('[ / ]　上一处 / 下一处',document.createElement('br'))
  }
  el('quality').onchange=()=>{quality(String(value('quality')));dirty=true}
  quality(String(value('quality')))
  const canvas=renderer.domElement
  const map=el('map'),radar=el('radar')
  const nav=navigation(f,(x,z)=>{
    const y=world.ground(x,z,500)
    if(!Number.isFinite(y)){
      el('destination').textContent='超出场景，请选择校内位置'
      return
    }
    const dest=f.p.clone().set(x,y+cfg.height,z)
    while(world.blocked(dest)&&dest.y<y+cfg.max)dest.y+=2
    if(world.blocked(dest))return
    f.reset();f.p.copy(dest);f.pitch=-.45
    if(z< -300)f.yaw=Math.PI
    if(x< -840&&z>=-300&&z< -270){f.pitch=-.55;f.yaw=1.50}
    if(x===628&&z===-390){f.yaw=3.42;f.pitch=-.5}
    view=-1;third=false
    closeMap()
  })
  function openMap(){
    keys.clear();f.stop();running=false;dirty=true
    el('destination').textContent='快捷定位'
    map.hidden=false;radar.hidden=true;panel.hidden=true
    if(document.pointerLockElement)document.exitPointerLock()
    nav.overview()
  }
  function closeMap(){
    map.hidden=true;dirty=true
    pause()
    start.click()
  }
  el('closeMap').onclick=closeMap
  function pause(){
    if(!map.hidden)return
    radar.hidden=true;running=false;panel.hidden=false;keys.clear();f.stop()
    if(document.pointerLockElement)document.exitPointerLock()
    title.textContent='飞行已暂停';start.textContent='继续飞行'
  }
  start.onclick=async()=>{
    try{await canvas.requestPointerLock()}catch{title.textContent='请允许浏览器锁定鼠标后重试'}
  }
  document.onpointerlockchange=()=>{
    if(document.pointerLockElement===canvas){running=true;panel.hidden=true;radar.hidden=false}
    else pause()
  }
  window.onblur=pause
  window.onresize=()=>{dirty=true;if(!map.hidden)nav.overview()}
  el('pause').onclick=pause
  el('pause').textContent='Esc 暂停'
  document.onmousemove=e=>{
    if(!running)return
    const s=value('sense')*cfg.sensitivity
    f.yaw-=e.movementX*s
    f.pitch=MathUtils.clamp(f.pitch-e.movementY*s,-cfg.limit,cfg.limit)
  }
  document.onwheel=e=>{
    if(running)f.speed=MathUtils.clamp(f.speed-Math.sign(e.deltaY),cfg.slow,cfg.fast)
  }
  document.onkeydown=e=>{
    if(!map.hidden){
      if(!e.repeat&&(e.code==='KeyM'||e.code==='Escape'))closeMap()
      return
    }
    if(e.code==='KeyM'&&!e.repeat&&!start.disabled){openMap();return}
    if(!running)return
    e.preventDefault()
    if(e.repeat)return
    keys.add(e.code.replace('Right','Left'))
    if(e.code==='KeyC')third=!third
    if(e.code==='KeyR'){
      if(view>=0)visit(0)
      else f.reset()
    }
    if(view>=0&&e.code==='BracketLeft')visit(-1)
    if(view>=0&&e.code==='BracketRight')visit(1)
    if(e.code==='KeyB')f.debug=!f.debug
    if(e.code==='KeyN'){
      f.stop();f.hit=undefined
      if(f.free&&world.blocked(f.p))f.reset()
      else f.free=!f.free
    }
    if(e.code==='KeyL'&&!f.free){f.stop();f.landing=true}
    if(e.code==='Escape')pause()
  }
  document.onkeyup=e=>keys.delete(e.code.replace('Right','Left'))
  let last=performance.now(),since=last,count=0
  function frame(now:number){
    requestAnimationFrame(frame)
    const dt=Math.min(.1,(now-last)/1000)
    last=now
    if(!running&&!dirty){since=now;count=0;return}
    dirty=false
    if(running)f.update(dt,keys)
    draw(f,third,dt)
    if(running)nav.tick(now)
    const depth=f.depth
    const altitude=depth||f.altitude
    el('measure').textContent=depth?'下潜':'离地'
    el('height').textContent=Number.isFinite(altitude)?altitude.toFixed(1):'—'
    el('speed').textContent=(f.velocity.length()*3.6).toFixed(1)
    el('mode').textContent=(third?'第三人称':'第一人称')+' · '+(f.landing?'降落':Math.round(f.speed*3.6)+' km/h')
    if(view>=0)el('mode').textContent='[ '+views[view].name+' ]　'+el('mode').textContent
    const info=el('info'),hit=f.hit
    info.hidden=!f.debug&&!f.free
    const fmt=(v:typeof f.p)=>v.toArray().map(x=>x.toFixed(2)).join(' ')
    if(!info.hidden)info.textContent=(f.free?'自由穿行 · N 恢复':'碰撞开启')+
      '  XYZ '+fmt(f.p)+'  AGL '+el('height').textContent+' m  '+f.cost.toFixed(3)+' ms'+
      (hit?'\n'+hit.name+'  接触 '+fmt(hit.point)+'  法向 '+fmt(hit.normal):'')
    count++
    if(now-since>=500){
      el('fps').textContent=Math.round(count*1000/(now-since))+' FPS'
      count=0;since=now
    }
  }
  frame(performance.now())
  console.info('Campus',performance.now(),renderer.info.render,renderer.info.memory)
  if(import.meta.env.DEV)Object.assign(window,{flight:f,renderer})
  bar.hidden=true;title.textContent=view>=0?views[view].name:'图书馆南广场'
  start.disabled=false;start.textContent='开始飞行'
}
el('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
init().catch(e=>{console.error(e);title.textContent='加载失败，请检查校园资源与 WebGL 2'})
