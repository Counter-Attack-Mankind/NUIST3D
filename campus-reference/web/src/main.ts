import './explore/screen.css'
import {controls,message,handheld,compact} from './explore/controls'
import {places} from './explore/path'
import {Explorer} from './explore/walk'
import {Ambience} from './explore/audio'
import {nearby} from './navigation'
import {photos} from './photo'
import {navigation} from './navigation'
import {MathUtils} from 'three'
import {Flight,cfg} from './flight'
import {campus} from './campus'
import {graphics} from './render'
import type {Target} from './renderperf/budget'
import {FrameMeter} from './renderperf/frame-meter'
import {clearMirror,warmMirror} from './water'
import east from './east.json'
import walk from '../../data/reconstruction/west/views.json'
import west from './west.json'

const el=(id:string)=>document.getElementById(id)!
const title=el('title'),start=el('start') as HTMLButtonElement
const panel=document.querySelector('main')!,bar=document.querySelector('progress')!
const value=(id:string)=>Number((el(id) as HTMLInputElement).value)
async function init(){
  const params=new URLSearchParams(location.search)
  if(compact){el('switchMode')?.remove();params.delete('evac')}
  const {renderer,scene,draw,quality,camera,climate,budget,applyBudget}=graphics()
  const {root,world,lod,source,fleet}=await campus(n=>{
    bar.value=n
    title.textContent=n>=1?'正在准备场景':'载入校园 '+Math.round(n*100)+'%'
  })
  scene.add(root)
  const f=new Flight(world)
  const keys=new Set<string>()
  let running=false,third=false,dirty=true
  const film=!params.has('video')&&/^([aw])\d+$/.test(params.get('film')??'')?params.get('film'):null
  const video=params.has('video')||!!film
  const level=params.has('level')
  type Recording={id:string,name:string,pose:number[],between:number[][],cut?:boolean,cutAt?:number}
  const track:Recording[]|null=film?(film.startsWith('a')
    ?(await import('../../data/reconstruction/dual/a.json')).default
    :(await import('../../data/reconstruction/dual/w.json')).default)
    :video?(await import('../../data/reconstruction/west_video/track.json')).default:null
  const stops=!track&&!params.has('evac')&&params.has('route')
    ?(await import('../../data/reconstruction/routes/views.json')).default:null
  const views=track??stops??(params.has('walk')?walk:params.has('west')?west:east)
  const samples=track?.flatMap(v=>[v.pose,...v.between])
  const anchor=film??(video?String(MathUtils.clamp(Math.floor(Number(params.get('video'))||0),0,views.length-1)):
    stops?params.get('route')||stops[0].id:params.get('walk')??params.get('west')??params.get('east'))
  let view=views.findIndex(v=>v.id===anchor)
  if(film&&view<0){
    const second=Number(film.slice(1))
    view=views.findIndex(v=>Number(v.id.slice(1))>=second)
    if(view<0)view=views.length-1
  }
  function lens(degrees:number){
    if(!(film||stops)||!Number.isFinite(degrees)||Math.abs(degrees-camera.fov)<.001)return
    camera.fov=degrees
    camera.updateProjectionMatrix()
  }
  let replay=false,clock=0
  function visit(delta:number){
    view=(view+delta+views.length)%views.length
    replay=false
    clock=view
    const [x,y,z,yaw,pitch]=views[view].pose
    keys.clear()
    f.reset()
    f.p.set(x,y,z)
    f.yaw=yaw
    f.pitch=pitch
    if(film||stops)lens(views[view].pose[6])
    f.roll=(video||stops)&&!level?views[view].pose[5]||0:0
    third=false
    dirty=true
  }
  if(view>=0){
    visit(0)
    panel.querySelector('p')?.prepend(video?'V　沿实景路线播放或暂停　[ / ]　前后 1 秒　Shift 加快至 10 秒':'[ / ]　上一处 / 下一处',document.createElement('br'))
  }
  const selected=params.get('quality')??(handheld?'low':null)
  if(selected&&['low','medium','high'].includes(selected)){
    (el('quality') as HTMLSelectElement).value=selected==='low'?'.72':selected==='high'?'1.5':'1'
  }
  const target=el('target') as HTMLSelectElement
  const adaptive=el('adaptive') as HTMLInputElement
  const chosen=params.get('target')
  if(chosen&&['60','90','120'].includes(chosen))target.value=chosen
  adaptive.checked=params.get('adaptive')==='1'
  let meter:FrameMeter|undefined
  const sampling=params.has('measure')
  const resizes:number[][]=[]
  function interrupt(reason:string){
    budget.resetClock()
    if(!meter)return
    meter.invalidate()
    meter=undefined
    console.info('Frame sample invalid',reason)
  }
  function apply(){
    const {scale,level}=budget.profile
    applyBudget()
    el('scaleNote').textContent=adaptive.checked?'比例 '+Math.round(scale*100)+'% · '+level+' 级':'锁定'
    if(meter)resizes.push([performance.now(),renderer.domElement.width,renderer.domElement.height,level])
    dirty=true
  }
  function setTarget(){
    interrupt('settings')
    budget.configure(target.value==='auto'?'auto':Number(target.value) as Target,adaptive.checked)
    apply()
  }
  target.onchange=adaptive.onchange=setTarget
  setTarget()
  el('quality').onchange=()=>{interrupt('quality');quality(String(value('quality')));dirty=true}
  document.addEventListener('visibilitychange',()=>interrupt('visibility'))
  addEventListener('resize',()=>interrupt('viewport'))
  let measured=false
  const canvasSize=()=>[renderer.domElement.width,renderer.domElement.height]
  function submitted(now:number){
    if(document.hidden){interrupt('hidden');return}
    if(sampling&&!measured){
      if(!meter){
        meter=new FrameMeter()
        resizes.length=0
        resizes.push([now,...canvasSize(),budget.profile.level])
      }
      const lastSize=resizes[resizes.length-1]
      if(lastSize[1]!==renderer.domElement.width||lastSize[2]!==renderer.domElement.height){
        interrupt('drawing buffer changed')
        return
      }
      const result=meter.tick(now)
      if(result){
        measured=true
        meter=undefined
        console.info('Frame sample',JSON.stringify({...result,resizes,target:target.value,adaptive:adaptive.checked}))
      }
    }
    if(budget.tick(now))apply()
  }
  quality(String(value('quality')))
  // Wait for the actual direct-view shader variants, including transparent
  // walls and instances first seen after turning a corner. The renderer uses
  // KHR_parallel_shader_compile where available.
  if(params.get('warm')!=='off'){
    title.textContent='正在准备校园材质'
    await renderer.compileAsync(scene,camera)
    if(value('quality')>=1)await warmMirror(renderer,scene,camera)
  }
  const canvas=renderer.domElement
  const audio=new Ambience()
  const walker=new Explorer(f,scene,fleet,audio,message)
  // Manual walking keeps its own preference across map, flight and vehicle changes.
  let walkThird=false
  const preferredView=()=>walker.active&&(walker.riding||walker.guitar||walker.guiding||walker.together||walkThird)
  const ui=controls(f,walker,audio,canvas,keys,action,()=>dirty=true)
  const photo=photos(f,camera,canvas,source)
  let capture=false,reading=0
  const pose=params.get('pose')?.split(',').map(Number)
  if(pose?.length===7&&pose.every(Number.isFinite)&&Math.abs(pose[0])<1300&&Math.abs(pose[2])<900&&Math.abs(pose[1])<400&&Math.abs(pose[4])<=cfg.limit){
    f.p.fromArray(pose);f.yaw=pose[3];f.pitch=pose[4];third=!!pose[5];f.free=!!pose[6]
    f.roll=MathUtils.clamp(Number(params.get('roll'))||0,-.7,.7)
    lens(cfg.fov)
    view=-1
  }
  // At the bridge, the first reflected scene compiles a second set of shaders.
  // Draw that pass behind the loading panel, without advancing the live camera.
  if(!film&&track&&view>=0&&view<3&&value('quality')>=1){
    title.textContent='准备桥面反射'
    await new Promise<void>(resolve=>requestAnimationFrame(()=>resolve()))
    const preview=new Flight(world)
    const pose=track[3].pose
    preview.p.fromArray(pose)
    preview.yaw=pose[3];preview.pitch=pose[4];preview.roll=level?0:pose[5]
    draw(preview,false,0,lod)
    clearMirror()
  }
  const map=el('map'),radar=el('radar')
  const nav=navigation(f,(x,z)=>{
    const place=Object.values(places).find(v=>x===v.p[0]&&z===v.p[1])
    if(ui.position!=='drone'){
      if(!walker.spawn(x,z,place?.yaw??f.yaw,x>365?-7.9:1.396,5.2)){
        el('destination').textContent='此处无法站立，请选附近空地'
        return
      }
      if(place===places.north)f.pitch=.072
      view=-1;third=preferredView();lens(cfg.fov)
      closeMap(true)
      return
    }
    const y=world.ground(x,z,500)
    if(!Number.isFinite(y)){
      el('destination').textContent='超出场景，请选择校内位置'
      return
    }
    const dest=f.p.clone().set(x,y+cfg.height,z)
    while(world.blocked(dest)&&dest.y<y+cfg.max)dest.y+=2
    if(world.blocked(dest))return
    if(walker.active)walker.fly()
    f.reset();f.p.copy(dest);f.pitch=-.45
    if(place)f.yaw=place.yaw
    if(z< -300)f.yaw=Math.PI
    if(x< -840&&z>=-300&&z< -270){f.pitch=-.55;f.yaw=1.50}
    if(x===628&&z===-390){f.yaw=3.42;f.pitch=-.5}
    lens(cfg.fov)
    view=-1;third=false
    closeMap(true)
  },walker)
  let returnToScene=false
  function openMap(){
    returnToScene=running
    if(running)ui.show(false)
    keys.clear();f.stop();running=false;dirty=true;replay=false
    el('destination').textContent='快捷定位'
    map.hidden=false;radar.hidden=true;panel.hidden=true
    if(document.pointerLockElement)document.exitPointerLock()
    nav.overview(true)
  }
  function closeMap(moved=false){
    map.hidden=true;dirty=true;panel.hidden=false
    if(moved){
      ui.located()
      title.textContent=nearby(f.p.x,f.p.z)
    }
    if(returnToScene||moved)start.click()
  }
  el('closeMap').onclick=()=>closeMap()
  el('openHudMap').onclick=el('mapOpen').onclick=radar.onclick=openMap
  function pause(){
    if(!map.hidden)return
    radar.hidden=true;running=false;panel.hidden=false;keys.clear();f.stop();ui.show(false)
    if(document.pointerLockElement)document.exitPointerLock()
    title.textContent=nearby(f.p.x,f.p.z)
  }
  function resume(){last=performance.now();running=true;panel.hidden=true;radar.hidden=false;ui.show(true);dirty=true}
  start.onclick=async()=>{
    const changed=ui.changed
    if(!ui.commit())return
    if(changed){
      third=preferredView();view=-1;replay=false;lens(cfg.fov)
    }
    if(ui.touch){resume();return}
    try{
      if(!canvas.requestPointerLock)throw Error()
      await canvas.requestPointerLock()
    }catch{ui.fallback();resume();message('可拖动画面环视，左下摇杆移动')}
  }
  document.onpointerlockchange=()=>{
    if(document.pointerLockElement===canvas)resume()
    else pause()
  }
  window.onblur=()=>{if(running)pause()}
  document.onvisibilitychange=()=>{if(running&&document.hidden)pause()}
  window.onresize=()=>{dirty=true;if(!map.hidden)nav.overview()}
  el('pause').onclick=pause
  el('pause').textContent=ui.touch?'暂停':'Esc 暂停'
  document.onmousemove=e=>{
    if(!running||replay||ui.touch)return
    ui.mouse(e.movementX,e.movementY)
  }
  document.onwheel=e=>{
    if(running&&!walker.active)f.speed=MathUtils.clamp(f.speed-Math.sign(e.deltaY),cfg.slow,cfg.fast)
  }
  function action(code:string){
    if(!running)return
    if(code==='KeyC'){
      third=!third
      if(walker.active&&!walker.riding&&!walker.guitar)walkThird=third
    }
    if(code==='Tab'){
      if(walker.active)walker.fly()
      else if(!walker.land())return
      view=-1;third=preferredView();replay=false;lens(cfg.fov);keys.clear()
      message(walker.name+'模式')
    }
    if(!walker.active)return
    if(code==='Space'&&!walker.riding&&!walker.guiding&&!walker.guitar)walker.requestJump()
    if(code==='KeyE'&&walker.mount())third=preferredView()
    if(code==='KeyJ'){walker.play();third=preferredView()}
    if(code==='KeyH')ui.note()
    if(code==='KeyG'){
      if(!walker.guiding&&!walker.directions&&!walker.nearMeet&&!walker.nearLake&&walker.p.distanceToSquared(walker.p.clone().set(-851.76,walker.p.y,-272.12))>16){
        pause()
        ;(el('journey') as HTMLDetailsElement).open=true
        el('journey').scrollIntoView({block:'nearest'})
      }else walker.guide()
      if(walker.guitar||walker.guiding)third=true
    }
    if(code==='KeyU')walker.toggleUmbrella()
    if(code==='KeyF'&&walker.riding)audio.bell()
  }
  document.onkeydown=e=>{
    if(!running&&e.target instanceof HTMLElement&&e.target.matches('textarea,input,select'))return
    if(!map.hidden){
      if(!e.repeat&&(e.code==='KeyM'||e.code==='Escape'))closeMap()
      return
    }
    if(e.code==='KeyM'&&!e.repeat&&!start.disabled){openMap();return}
    if(!running)return
    e.preventDefault()
    if(e.repeat)return
    if(video&&view>=0&&e.code==='KeyV'){
      if(replay){replay=false;f.stop()}
      else{
        if(view===views.length-1)visit(1)
        if(Math.floor(clock)!==view)clock=view
        f.stop();keys.clear();third=false;f.free=false;f.hit=undefined
        replay=true
      }
      return
    }
    if(replay&&/^(Key[WASDQEFLN]|Space|Arrow)/.test(e.code)){replay=false;clock=view;f.stop()}
    if(/^(Key[WASDQEFLN]|Space|Arrow)/.test(e.code))f.roll=0
    keys.add(e.code.replace('Right','Left'))
    if(e.code==='KeyP')capture=true
    if(e.code==='KeyK')photo.copy(third)
    action(e.code)
    if(e.code==='KeyR'){
      if(view>=0)visit(0)
      else walker.reset()
    }
    const step=(video||stops)&&e.shiftKey?10:1
    if(view>=0&&e.code==='BracketLeft')visit(-step)
    if(view>=0&&e.code==='BracketRight')visit(step)
    if(e.code==='KeyB')f.debug=!f.debug
    if(!walker.active&&e.code==='KeyN'){
      f.stop();f.hit=undefined
      if(f.free&&world.blocked(f.p))f.reset()
      else f.free=!f.free
    }
    if(!walker.active&&e.code==='KeyL'&&!f.free){f.stop();f.landing=true}
    if(e.code==='Escape')pause()
  }
  document.onkeyup=e=>keys.delete(e.code.replace('Right','Left'))
  let last=performance.now(),since=last,count=0
  function frame(now:number){
    requestAnimationFrame(frame)
    const elapsed=Math.max(0,(now-last)/1000)
    const dt=Math.min(.25,elapsed)
    last=now
    if(!running)interrupt('pause')
    if(!running&&!dirty){since=now;count=0;return}
    dirty=false
    if(running&&replay&&samples){
      clock=Math.min(views.length-1,clock+Math.min(.25,elapsed))
      view=Math.floor(clock)
      const index=Math.floor(clock*5)
      const a=samples[index],b=samples[Math.min(index+1,samples.length-1)]
      // Preserve the motion before and after a cut, never fly between unrelated locations.
      const shot=track?.[view]
      const cut=shot?.cut&&index%5+1===(shot.cutAt??5)
      const u=cut?0:clock*5-index
      if(film)lens(MathUtils.lerp(a[6],b[6],u))
      f.velocity.set(b[0]-a[0],b[1]-a[1],b[2]-a[2])
      f.p.fromArray(a).addScaledVector(f.velocity,u)
      f.velocity.multiplyScalar(cut?0:5)
      f.yaw=a[3]+Math.atan2(Math.sin(b[3]-a[3]),Math.cos(b[3]-a[3]))*u
      f.pitch=MathUtils.lerp(a[4],b[4],u)
      f.roll=level?0:(a[5]||0)+Math.atan2(Math.sin((b[5]||0)-(a[5]||0)),Math.cos((b[5]||0)-(a[5]||0)))*u
      if(clock===views.length-1){replay=false;f.stop()}
    }else if(running){
      const [mx,my]=ui.axes()
      // Keep flight and walking on the same clock at low frame rates. Take
      // small collision steps even when the GPU misses several display frames.
      const steps=Math.max(1,Math.ceil(dt/.1))
      for(let i=0;i<steps;i++){
        if(walker.active)walker.update(dt/steps,keys,mx,my)
        else f.update(dt/steps,keys,mx,my)
      }
    }
    draw(f,third,running?dt:0,lod,walker.active?walker:undefined)
    if(running)submitted(performance.now())
    if(running)audio.tick(dt,f.p,f.velocity.length(),walker.foot.surface,walker.active&&!walker.riding&&walker.grounded,walker.riding,walker.coverage)
    if(capture){capture=false;void photo.shoot(third).catch(()=>title.textContent='拍照失败')}
    if(now>=reading){
      document.body.classList.toggle('follow',third)
      document.body.classList.toggle('playing',walker.guitar)
      photo.tick(third);ui.status();reading=now+100
    }
    if(running)nav.tick(now)
    const depth=f.depth
    const altitude=depth||f.altitude
    el('measure').textContent=depth?'下潜':'离地'
    el('height').textContent=Number.isFinite(altitude)?altitude.toFixed(1):'—'
    el('speed').textContent=(f.velocity.length()*3.6).toFixed(1)
    el('mode').textContent=(third?'第三人称':'第一人称')+' · '+(f.landing?'降落':Math.round(f.speed*3.6)+' km/h')
    if(walker.active)el('mode').textContent=walker.name+(third?' · 第三人称':' · 第一人称')+(walker.together?' · 同行':'')+(walker.guiding?' · 漫步中':'')
    if(replay)el('mode').textContent='路线播放 · V 暂停'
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
  if(import.meta.env.DEV)Object.assign(window,{flight:f,renderer,lod,scene,walker,audio,camera,climate,budget})
  bar.hidden=true;title.textContent=params.has('pose')?'已载入机位':view>=0?views[view].name:'图书馆南广场'
  start.disabled=false;ui.ready()
}
el('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
init().catch(e=>{console.error(e);title.textContent='加载失败，请检查校园资源与 WebGL 2'})
