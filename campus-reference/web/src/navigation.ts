import data from './navigation.json'
import type {Explorer} from './explore/walk'
import type {Flight} from './flight'

const sports=[
  {name:'西苑篮球场',x:-900,z:170},
  {name:'西苑排球场',x:-883,z:218},
  {name:'西苑操场',x:-726,z:156},
  {name:'西苑文创街区',x:-831,z:182},
  {name:'中苑操场',x:-370,z:249}
]
const sites=[
  ...sports,
  {name:'文 17',x:-851.76,z:-272.12},{name:'文 10',x:-754.13,z:-28.05},
  {name:'天鹅湖栈道',x:-545.8,z:310.14},{name:'滨江楼北',x:-755.49,z:309.136},
  {name:'西苑北门',x:-767,z:-302},
  {name:'文园',x:-854,z:-230},
  {name:'西苑长望街区',x:-903,z:-291},
  {name:'中苑长望街区',x:-40,z:219},
  {name:'图书馆',x:-247,z:73},
  {name:'群英河',x:628,z:-390}
]
const labels=[...data.labels.slice().reverse(),...data.buildings].filter(b=>b.name).map(b=>{
  const xs=b.pts.map(p=>p[0]),zs=b.pts.map(p=>p[1])
  const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
  return {x,z,name:b.name,major:/门$|长望街区|图书馆|气象楼|文德楼|体育馆|见山园|聚贤桥|群英河|食堂|厚善园|逸夫楼|长望塔|水云方|风云剧场/.test(b.name)}
}).sort((a,b)=>Number(b.major)-Number(a.major))

labels.unshift(...sports.map(p=>({...p,major:true})))
export function nearby(x:number,z:number){
  if(Math.hypot(x+851.76,z+272.12)<16)return '文园 16 / 17 幢门厅'
  if(Math.hypot(x+748.63,z+28.367)<12)return '文园 9 / 10 幢门厅'
  if(Math.hypot(x+545.8,z-310.14)<12)return '天鹅湖木栈道'
  let name='校园',best=160
  for(const p of labels){
    const d=Math.hypot(x-p.x,z-p.z)
    if(d<best){best=d;name=p.name}
  }
  return name+'附近'
}

// One raster for both viewports. Z increases down the map, east is right.
function cartography(resolution:number){
  const base=document.createElement('canvas')
  base.width=2400*resolution;base.height=1400*resolution
  const c=base.getContext('2d')!
  c.setTransform(resolution,0,0,resolution,base.width/2,620*resolution)
  function path(pts:number[][]){
    c.beginPath()
    for(const [x,y] of pts)c.lineTo(x,y)
  }
  function fill(pts:number[][],color:string){
    path(pts);c.closePath();c.fillStyle=color;c.fill()
  }
  fill(data.ground,'#dce7d4')
  for(const p of data.pitches)fill(p,'#acd4b4')
  c.lineJoin=c.lineCap='round'
  for(const edge of [true,false])for(const r of data.roads){
    path(r.pts)
    c.lineWidth=Math.max(2.5,r.width)+(edge?1.5:0)
    c.strokeStyle=edge?'#c5cfc4':'#fffef8'
    c.stroke()
  }
  // Only the local D trial supplies the actual sidewalk faces. Keep baseline navigation intact.
  const walks=import.meta.env.VITE_TRIAL_WALKS as unknown as number[][][]|undefined
  if(Array.isArray(walks))for(const polygon of walks)fill(polygon,'#d4c5ae')
  for(const p of data.water)fill(p,'#78c6df')
  for(const b of data.buildings){
    fill(b.pts,'#b0bdc6')
    c.strokeStyle='#8d9fab';c.lineWidth=1.4;c.stroke()
  }
  return base
}

export function navigation(f:Flight,go:(x:number,z:number)=>void,walker:Explorer){
  const base=cartography(navigator.maxTouchPoints>1&&innerWidth<1100?1:2)
  const small=document.querySelector<HTMLCanvasElement>('#mini')!
  const large=document.querySelector<HTMLCanvasElement>('#atlas')!
  const msg=document.getElementById('destination')!
  let cx=0,cz=80,zoom=1,px=0,py=0,pointer=-1,dragged=false
  const fit=()=>Math.min(large.clientWidth/2400,large.clientHeight/1400)*zoom
  function bound(){
    const dx=Math.max(0,1200-large.clientWidth/(2*fit()))
    const dz=Math.max(0,700-large.clientHeight/(2*fit()))
    cx=Math.max(-dx,Math.min(dx,cx))
    cz=Math.max(80-dz,Math.min(80+dz,cz))
  }
  function scaleBy(factor:number,x=cx,z=cz){
    const before=zoom
    zoom=Math.max(1,Math.min(10,zoom*factor))
    cx=x+(cx-x)*before/zoom;cz=z+(cz-z)*before/zoom
    bound();draw(large,true)
  }
  document.getElementById('scope')!.onclick=()=>scaleBy(.05)
  document.getElementById('zoomIn')!.onclick=()=>scaleBy(1.64)
  document.getElementById('zoomOut')!.onclick=()=>scaleBy(1/1.64)
  const locate=(e:MouseEvent)=>{
    const r=large.getBoundingClientRect()
    return [(e.clientX-r.left-r.width/2)/fit()+cx,(e.clientY-r.top-r.height/2)/fit()+cz]
  }
  large.onmousemove=e=>{
    const [x,z]=locate(e)
    const near=labels.filter(l=>Math.hypot(x-l.x,z-l.z)<36).sort((a,b)=>Math.hypot(x-a.x,z-a.z)-Math.hypot(x-b.x,z-b.z))[0]
    msg.textContent=(near?.name||'定位')+'　X '+Math.round(x)+'　Z '+Math.round(z)
  }
  large.onpointerdown=e=>{
    if(pointer!==-1||e.button!==0)return
    pointer=e.pointerId;large.setPointerCapture(pointer)
    px=e.clientX;py=e.clientY;dragged=false
  }
  large.onpointermove=e=>{
    if(e.pointerId!==pointer)return
    if(!dragged&&Math.hypot(e.clientX-px,e.clientY-py)<5)return
    dragged=true;cx-=(e.clientX-px)/fit();cz-=(e.clientY-py)/fit()
    px=e.clientX;py=e.clientY;bound();draw(large,true)
  }
  large.onlostpointercapture=e=>{if(e.pointerId===pointer)pointer=-1}
  large.onwheel=e=>{
    e.preventDefault()
    const [x,z]=locate(e)
    scaleBy(e.deltaY<0?1.25:.8,x,z)
  }
  large.onclick=e=>{if(!dragged){const [x,z]=locate(e);go(x,z)}}
  for(const s of sites){
    const b=document.createElement('button')
    b.textContent=s.name;b.onclick=()=>go(s.x,s.z)
    document.getElementById('sites')!.append(b)
  }
  function draw(canvas:HTMLCanvasElement,big:boolean){
    const w=canvas.clientWidth,h=canvas.clientHeight
    if(!w||!h)return
    const ratio=Math.min(devicePixelRatio,2)
    if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){
      canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio)
    }
    const c=canvas.getContext('2d')!
    const scale=big?fit():w/310
    const tx=w/2-(big?cx:f.p.x)*scale,ty=h/2-(big?cz:f.p.z)*scale
    c.setTransform(ratio,0,0,ratio,0,0)
    c.fillStyle='#eff1e9';c.fillRect(0,0,w,h)
    c.drawImage(base,tx-1200*scale,ty-620*scale,2400*scale,1400*scale)
    const px=tx+f.p.x*scale,py=ty+f.p.z*scale
    c.textAlign='center';c.textBaseline='middle';c.lineJoin='round'
    const occupied=[[px,py,10],[w-17,18,14]]
    const route=walker.remaining
    if(route.length){
      c.lineCap='round'
      c.beginPath()
      c.moveTo(px,py)
      for(const [x,z]of route)c.lineTo(tx+x*scale,ty+z*scale)
      c.strokeStyle='#fff';c.lineWidth=5;c.stroke()
      c.strokeStyle='#007c75';c.lineWidth=2.8;c.stroke()
      const [x,z]=route[route.length-1]
      const x1=tx+x*scale,y1=ty+z*scale
      c.beginPath();c.arc(x1,y1,4.5,0,Math.PI*2)
      c.fillStyle='#007c75';c.fill();c.lineWidth=2;c.strokeStyle='#fff';c.stroke()
      occupied.push([x1,y1,5])
    }
    if(!big&&walker.active&&!walker.riding){
      const spots:number[][]=[]
      for(const bike of walker.fleet.vehicles){
        const x=tx+bike.p.x*scale,y=ty+bike.p.z*scale
        if(x<4||y<4||x>w-4||y>h-4||spots.some(([a,b])=>(x-a)**2+(y-b)**2<72))continue
        c.beginPath();c.arc(x,y,3.5,0,Math.PI*2)
        c.fillStyle=bike.model?'#605db0':'#167bb5';c.fill()
        c.strokeStyle='#fff';c.lineWidth=1.25;c.stroke()
        spots.push([x,y])
      }
    }
    for(const l of labels){
      let x=tx+l.x*scale
      let y=ty+l.z*scale
      if(Math.abs(x-px)<45&&Math.abs(y-py)<16)y=py+20
      if(y<10||y>h-10||x<0||x>w)continue
      if(big&&scale<.35&&!l.major)continue
      c.font=(l.major?'bold 13':'12')+'px "Microsoft YaHei",sans-serif'
      const r=c.measureText(l.name).width/2+3
      if(sports.some(s=>s.name===l.name)){
        const ax=x,ay=ty+l.z*scale
        x=Math.min(w-r,Math.max(r,x))
        const free=[0,18,-18,36,-36,54,-54].map(d=>y+d).find(v=>v>=10&&v<h-10&&!occupied.some(([u,t,a])=>Math.abs(x-u)<r+a&&Math.abs(v-t)<16))
        if(free!==undefined)y=free
        c.strokeStyle='#19796c';c.lineWidth=1;c.beginPath();c.moveTo(ax,ay);c.lineTo(x,y);c.stroke()
        c.fillStyle='#19796c';c.fillRect(ax-2,ay-2,4,4)
      }
      if(x<r||x>w-r||occupied.some(([u,v,a])=>Math.abs(x-u)<r+a&&Math.abs(y-v)<16))continue
      occupied.push([x,y,r])
      c.lineWidth=3;c.strokeStyle='#fffffff2';c.strokeText(l.name,x,y)
      c.fillStyle=l.major?'#075851':'#364758';c.fillText(l.name,x,y)
    }
    c.fillStyle='#143943';c.font='bold 12px system-ui';c.fillText('↑',w-17,10);c.fillText('N',w-17,23)
    c.save();c.translate(px,py);c.rotate(-f.yaw)
    c.fillStyle='#d6253744';c.beginPath();c.moveTo(0,0);c.arc(0,0,25,-2.15,-.99);c.fill()
    c.beginPath();c.arc(0,0,6,0,Math.PI*2);c.fillStyle='#e32032';c.fill()
    c.strokeStyle='#fff';c.lineWidth=2;c.stroke();c.restore()
  }
  let last=-Infinity
  return {overview:(open=false)=>{
    if(open){
      zoom=large.clientHeight>large.clientWidth?Math.min(4,large.clientHeight/large.clientWidth*2.25):1
      cx=f.p.x;cz=f.p.z
    }
    bound();draw(large,true)
  },tick:(now:number)=>{
    if(now-last>80){draw(small,false);last=now}
  }}
}
