import data from './navigation.json'
import type {Flight} from './flight'

const sites=[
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

// One raster for both viewports. Z increases down the map, east is right.
function cartography(){
  const base=document.createElement('canvas')
  base.width=4800;base.height=2800
  const c=base.getContext('2d')!
  c.setTransform(2,0,0,2,2400,1240)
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
  for(const p of data.water)fill(p,'#78c6df')
  for(const b of data.buildings){
    fill(b.pts,'#b0bdc6')
    c.strokeStyle='#8d9fab';c.lineWidth=1.4;c.stroke()
  }
  return base
}

export function navigation(f:Flight,go:(x:number,z:number)=>void){
  const base=cartography()
  const small=document.querySelector<HTMLCanvasElement>('#mini')!
  const large=document.querySelector<HTMLCanvasElement>('#atlas')!
  const msg=document.getElementById('destination')!
  const fit=()=>Math.min(large.clientWidth/2400,large.clientHeight/1400)
  const locate=(e:MouseEvent)=>{
    const r=large.getBoundingClientRect()
    return [(e.clientX-r.left-r.width/2)/fit(),(e.clientY-r.top-r.height/2)/fit()+80]
  }
  large.onmousemove=e=>{
    const [x,z]=locate(e)
    const near=labels.find(l=>Math.hypot(x-l.x,z-l.z)<36)
    msg.textContent=(near?.name||'定位')+'　X '+Math.round(x)+'　Z '+Math.round(z)
  }
  large.onclick=e=>{const [x,z]=locate(e);go(x,z)}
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
    const tx=w/2-(big?0:f.p.x)*scale,ty=h/2-(big?80:f.p.z)*scale
    c.setTransform(ratio,0,0,ratio,0,0)
    c.fillStyle='#eff1e9';c.fillRect(0,0,w,h)
    c.drawImage(base,tx-1200*scale,ty-620*scale,2400*scale,1400*scale)
    const px=tx+f.p.x*scale,py=ty+f.p.z*scale
    c.textAlign='center';c.textBaseline='middle';c.lineJoin='round'
    const occupied=[[px,py,10],[w-17,18,14]]
    for(const l of labels){
      const x=tx+l.x*scale
      let y=ty+l.z*scale
      if(Math.abs(x-px)<45&&Math.abs(y-py)<16)y=py+20
      if(y<10||y>h-10||x<0||x>w)continue
      if(big&&scale<.35&&!l.major)continue
      c.font=(l.major?'bold 13':'12')+'px "Microsoft YaHei",sans-serif'
      const r=c.measureText(l.name).width/2+3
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
  return {overview:()=>draw(large,true),tick:(now:number)=>{
    if(now-last>80){draw(small,false);last=now}
  }}
}
