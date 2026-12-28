import * as T from 'three'

// Positions coincide with park.py in Blender coordinates converted to (x,z,-y).
// The same clock drives the trajectories and the ripple field in the water.
export const pumps=[new T.Vector2(-562.735,294.31),new T.Vector2(-552.93,333.65)]
export function aerators(time:{value:number}){
  const geom=new T.BufferGeometry()
  const positions:number[]=[],velocity:number[]=[],attrs:number[]=[]
  let seed=271
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  for(const p of pumps){
    for(let i=0;i<15680;i++){
      const a=(i%4)*Math.PI/2+.515+(rand()+rand()-1)*.72
      const speed=3.98+(rand()+rand()-1)*1.69
      const rise=6.51+1.56*(rand()+rand()-1)-.398*(speed-4)
      positions.push(p.x,-.776,p.y)
      velocity.push(Math.cos(a)*speed,rise,Math.sin(a)*speed)
      attrs.push(rand(),rand(),rand())
    }
  }
  geom.setAttribute('position',new T.Float32BufferAttribute(positions,3))
  geom.setAttribute('ejection',new T.Float32BufferAttribute(velocity,3))
  geom.setAttribute('drop',new T.Float32BufferAttribute(attrs,3))
  geom.computeBoundingSphere()
  geom.boundingSphere!.radius+=13
  const mat=new T.ShaderMaterial({
    uniforms:{clock:time},
    depthWrite:false,transparent:true,
    vertexShader:`
      attribute vec3 ejection;
      attribute vec3 drop;
      uniform float clock;
      varying float opacity;
      varying vec2 axis;
      varying float spread;
      void main(){
        float tmax=(ejection.y+sqrt(ejection.y*ejection.y+7.14168))/9.81;
        float t=fract(clock/tmax+drop.x)*tmax;
        vec3 pos=position+ejection*t;
        pos.y-=4.905*t*t;
        pos.x+=.16*t*t;
        vec4 eye=modelViewMatrix*vec4(pos,1.);
        float dist=-eye.z;
        vec3 speed=ejection+vec3(.32*t,-9.81*t,0.);
        vec4 velocity=projectionMatrix*vec4(mat3(modelViewMatrix)*speed,0.);
        vec2 direction=velocity.xy*eye.z-eye.xy*velocity.z;
        axis=normalize(vec2(direction.x,-direction.y)+.00001);
        float mist=step(.874,drop.z);
        float size=projectionMatrix[1][1]*(26.+18.*drop.y+112.*mist)/max(.5,dist);
        gl_PointSize=clamp(size,1.2,28.);
        spread=mix(clamp(.151+.87/gl_PointSize,.12,.74),.92,mist);
        float fade=(1.-smoothstep(.21,1.28,t)*.57)*(1.-smoothstep(124.,178.,dist));
        opacity=mix(.34+.26*drop.z,.051,mist)*min(1.,size)*fade*step(-1.14,cameraPosition.y);
        gl_Position=projectionMatrix*eye;
      }
    `,
    fragmentShader:`
      varying float opacity;
      varying vec2 axis;
      varying float spread;
      void main(){
        vec2 offset=gl_PointCoord*2.-1.;
        vec2 q=vec2(dot(offset,axis),dot(offset,vec2(-axis.y,axis.x))/spread);
        float a=1.-dot(q,q);
        if(a<.01)discard;
        gl_FragColor=vec4(.78,.89,.95,a*a*opacity);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `
  })
  const points=new T.Points(geom,mat)
  points.name='临江楼 · 湖心水花'
  points.renderOrder=2
  const centre=new T.Vector3()
  points.onBeforeRender=(_r,_s,camera)=>{
    const sphere=geom.boundingSphere!
    const depth=-centre.copy(sphere.center).applyMatrix4(camera.matrixWorldInverse).z
    const show=camera.position.y>=-1.14&&depth<178+sphere.radius
    geom.setDrawRange(0,show?geom.attributes.position.count:0)
  }
  return points
}

