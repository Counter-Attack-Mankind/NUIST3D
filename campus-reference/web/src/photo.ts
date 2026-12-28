import {climate} from './explore/weather'
import type {PerspectiveCamera} from 'three'
import type {Flight} from './flight'
import {nearby} from './navigation'

type Folder=FileSystemDirectoryHandle & {queryPermission:(p:{mode:'readwrite'})=>Promise<PermissionState>}
const el=(id:string)=>document.getElementById(id)!
const deg=180/Math.PI
const round=(n:number)=>+n.toFixed(5)
let timer=0
function toast(s:string){
  const box=el('notice')
  box.textContent=s;box.hidden=false
  clearTimeout(timer);timer=window.setTimeout(()=>box.hidden=true,3500)
}
export function photos(f:Flight,camera:PerspectiveCamera,canvas:HTMLCanvasElement,source:string){
  let dir:Folder|undefined
  const picker=(window as Window & {showDirectoryPicker?:(opts:object)=>Promise<Folder>}).showDirectoryPicker
  const state=()=>el('album').textContent=dir?dir.name:'默认下载'
  const db=new Promise<IDBDatabase>((resolve,reject)=>{
    const r=indexedDB.open('nuist-photos',1)
    r.onupgradeneeded=()=>r.result.createObjectStore('settings')
    r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)
  })
  db.then(d=>{
    const req=d.transaction('settings').objectStore('settings').get('dir')
    req.onsuccess=async()=>{
      const saved=req.result as Folder|undefined
      if(!dir&&saved&&await saved.queryPermission({mode:'readwrite'}).catch(()=>false)==='granted'){dir=saved;state()}
    }
  }).catch(()=>{})
  el('folder').onclick=async()=>{
    if(!picker){toast('请使用本机 Chrome 选择文件夹，当前使用浏览器下载');return}
    try{
      dir=await picker.call(window,{id:'nuist3d',mode:'readwrite'})
      state()
      ;(await db).transaction('settings','readwrite').objectStore('settings').put(dir,'dir')
    }catch(e){if((e as Error).name!=='AbortError')toast('未能记住目录，请检查文件夹权限')}
  }
  function read(third:boolean){
    const {x,y,z}=f.p
    const place=nearby(x,z)
    const heading=(((-f.yaw*deg)%360)+360)%360
    const altitude=f.altitude
    const pose=[x,y,z,f.yaw,f.pitch,+third,+f.free].map(round)
    const url=new URL(location.pathname,location.href)
    const sceneParams=new URLSearchParams(location.search)
    for(const option of ['video','sky'])if(sceneParams.has(option))url.searchParams.set(option,sceneParams.get(option)!)
    url.searchParams.set('time',String(round(climate.hour)))
    url.searchParams.set('weather',climate.weather)
    if(f.roll)url.searchParams.set('roll',String(round(f.roll)))
    url.searchParams.set('pose',pose.join(','))
    const text=[place+' · '+(third?'跟随':'机头'), 'X '+x.toFixed(1)+'　Z '+z.toFixed(1),
      'Y '+y.toFixed(1)+' m · 离地 '+(Number.isFinite(altitude)?altitude.toFixed(1):'—')+' m',
      '航向 '+(Math.round(heading)%360)+'°　俯仰 '+(f.pitch*deg).toFixed(1)+'°']
    return {place,pose,heading:round(heading),altitude,source,text,url:url.href,eye:camera.position.toArray(),fov:camera.fov,aspect:camera.aspect,width:canvas.width,height:canvas.height}
  }
  async function shoot(third:boolean){
    const m=read(third),time=new Date().toISOString(),folder=dir
    const name='NUIST-'+time.replace(/[:.]/g,'-')+'-'+Math.random().toString(36).slice(2,7)
    const paper=document.createElement('canvas')
    paper.width=canvas.width
    const font=Math.max(10,Math.floor(Math.min(24,paper.width/38)))
    paper.height=canvas.height+font*4
    const c=paper.getContext('2d')!
    c.drawImage(canvas,0,0)
    c.fillStyle='#112934';c.fillRect(0,canvas.height,paper.width,font*4)
    c.fillStyle='#beffed';c.font=font+'px "Microsoft YaHei",sans-serif'
    c.fillText(m.text.join('   '),font,canvas.height+font*1.55,paper.width-2*font)
    c.fillText('NUIST3D   ?pose='+m.pose.join(',')+'   ·   '+source.slice(0,8),font,canvas.height+font*3.15,paper.width-2*font)
    const png=await new Promise<Blob|null>(resolve=>paper.toBlob(resolve))
    if(!png){toast('拍照失败');return}
    if(folder)try{
      for(const [ext,data] of [['png',png],['json',JSON.stringify({...m,time},null,2)]] as const){
        const handle=await folder.getFileHandle(name+'.'+ext,{create:true})
        const stream=await handle.createWritable()
        await stream.write(data);await stream.close()
      }
      toast('已保存至 '+folder.name+' · PNG + JSON');return
    }catch{dir=undefined;state()}
    const a=document.createElement('a')
    a.download=name+'.png';a.href=URL.createObjectURL(png);a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),30000)
    toast((folder?'目录不可写，':'')+'照片已交给浏览器下载')
  }
  return {shoot,tick:(third:boolean)=>el('telemetry').textContent=read(third).text.join('\n'),
    copy:(third:boolean)=>navigator.clipboard?.writeText(read(third).url).then(()=>toast('机位链接已复制')).catch(()=>toast('剪贴板不可用，请按 P 拍照'))}
}
