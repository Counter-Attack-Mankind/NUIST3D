import * as T from 'three'
import data from './navigation.json'

// Wanjiaba Road's two GLB nodes contain only lane dashes. Paint on the exposed
// ground itself so paths, kerbs and other higher geometry keep their own surface.
export function northRoad(material:T.MeshStandardMaterial,asphalt:T.Texture){
  const mask=document.createElement('canvas')
  mask.width=4096;mask.height=512
  const ctx=mask.getContext('2d')!
  ctx.setTransform(3,0,0,3,3240,1380)
  ctx.lineJoin='round';ctx.strokeStyle='white'
  for(const road of data.roads){
    if(!['R422681312_0','R588006881_0'].includes(road.id))continue
    ctx.beginPath()
    for(const [x,z] of road.pts)ctx.lineTo(x,z)
    ctx.lineWidth=road.width;ctx.stroke()
  }
  const tex=new T.CanvasTexture(mask)
  tex.flipY=false
  material.onBeforeCompile=s=>{
    s.uniforms.uRoad={value:tex};s.uniforms.uPaving={value:asphalt}
    s.vertexShader='varying vec2 vGround;\n'+s.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      vGround=(modelMatrix*vec4(transformed,1.)).xz;
    `)
    s.fragmentShader='varying vec2 vGround; uniform sampler2D uRoad,uPaving;\n'+s.fragmentShader
      .replace('#include <map_fragment>',`
        #include <map_fragment>
        vec2 at=(vGround+vec2(1080.,460.))*3./vec2(4096.,512.);
        float mask=texture2D(uRoad,at).a;
        diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(uPaving,vGround/4.).rgb,mask);
      `)
  }
}
