import * as T from 'three'
import {Form,V} from './form'

function canopy(parent:T.Group,friend:boolean){
  const frame=new Form(),cloth=new Form(),edge=0x203535,tape=0xe7ddc7
  frame.rod(edge,V(0,-.074),V(0,.926),.0062)
    .rod(0x644533,V(0,-.082),V(0,.064),.017)
  for(let j=0;j<10;j++){
    const point=(u:number,r:number)=>{
      const a=(j+u)*Math.PI/5
      const shape=Math.sin(u*Math.PI)
      const width=.626*r*(1-.04*shape*r)
      const h=.893-.161*r*r-.095*r**6-.025*shape*r
      return V(width*Math.cos(a),h,width*Math.sin(a))
    }
    const pos:number[]=[]
    for(let i=0;i<7;i++){
      const a=i/7,b=(i+1)/7
      frame.rod(edge,point(0,a),point(0,b),.003)
      for(let k=0;k<5;k++){
        const left=k/5,right=(k+1)/5
        for(const p of [point(left,a),point(right,b),point(left,b),point(left,a),point(right,a),point(right,b)])pos.push(...p.toArray())
        if(i===6)frame.rod(tape,point(left,1),point(right,1),.003)
      }
    }
    cloth.add(friend?(j%2?0xce8664:0xb46859):(j%2?0x176573:0x215b65),new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(pos,3)))
    frame.rod(edge,V(0,.5,0),point(0,.624),.0038)
  }
  frame.finish(parent)
  cloth.finish(parent,new T.MeshStandardMaterial({vertexColors:true,roughness:.53,side:T.DoubleSide,emissive:0x071412}))
}

function guitar(parent:T.Group){
  const f=new Form(),rose=0x623221,spruce=0xd4944d,steel=0xd1c7b0
  const outline=new T.Shape()
  outline.moveTo(-.267,0)
  for(const s of [1,-1]){
    const a=s>0
    if(a){
      outline.bezierCurveTo(-.267,.172,-.17,.18,-.1,.151)
      outline.bezierCurveTo(.021,.097,.011,.169,.103,.191)
      outline.bezierCurveTo(.211,.218,.272,.12,.272,0)
    }else{
      outline.bezierCurveTo(.272,-.12,.211,-.218,.103,-.191)
      outline.bezierCurveTo(.011,-.169,.021,-.097,-.1,-.151)
      outline.bezierCurveTo(-.17,-.18,-.267,-.172,-.267,0)
    }
  }
  function board(c:number,z:number,thick:number,scale:number){
    f.add(c,new T.ExtrudeGeometry(outline,{curveSegments:12,depth:thick,bevelThickness:.003,bevelSize:.003,bevelSegments:2}).scale(scale,scale,1).translate(0,0,z))
  }
  board(rose,-.048,.097,1)
  board(0xfbe6b1,-.052,.004,1)
  board(spruce,-.055,.004,.978)
  for(const [r,c,z]of [[.061,rose,-.06],[.058,steel,-.061],[.054,rose,-.062],[.048,0x1d1313,-.063]])
    f.add(c,new T.CircleGeometry(r,42).translate(-.062,0,z))
  const block=(c:number,x:number,y:number,z:number,w:number,h:number,d:number)=>f.add(c,new T.BoxGeometry(w,h,d).translate(x,y,z))
  block(rose,.108,0,-.064,.034,.16,.017)
  block(0xffe9c6,.106,0,-.074,.004,.071,.004)
  block(rose,-.472,0,-.033,.47,.058,.046)
  block(0x392120,-.391,0,-.06,.535,.058,.01)
  block(rose,-.735,0,-.035,.159,.074,.031)
  for(let i=0;i<20;i++){
    const x=.106-.762*Math.pow(2,-i/12)
    block(steel,x,0,-.066,.0023,.057,.002)
    if([3,5,7,9,12,15].includes(i))f.oval(steel,x-.013,0,-.065,.003,.003,.002)
  }
  for(let i=0;i<6;i++){
    const x=-.695-(i%3)*.039,y=(i-2.5)*.0096,s=i<3?-1:1
    f.rod(steel,V(x,s*.022,-.05),V(x,s*.046,-.05),.004)
      .oval(steel,x,s*.049,-.05,.009,.007,.004)
      .rod(steel,V(x,s*.022,-.05),V(-.656,y,-.07),.00065)
      .rod(steel,V(-.656,y,-.07),V(.106,y*1.24,-.076),.00066)
  }
  f.finish(parent)
}

export function accessories(root:T.Group,friend=false){
  const umbrella=new T.Group(),instrument=new T.Group()
  root.add(umbrella,instrument)
  canopy(umbrella,friend)
  if(!friend)guitar(instrument)
  instrument.position.set(.226,1.061,-.223)
  instrument.rotation.z=-.216
  instrument.rotation.x=-.144
  return {umbrella,instrument}
}
