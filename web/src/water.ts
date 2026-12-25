import {DataTexture,LinearFilter,LinearMipmapLinearFilter,RepeatWrapping,type MeshStandardMaterial} from 'three'

// Shared across the five inland water meshes. No vertex displacement or extra render pass.
export const waterTime={value:0}

// Periodic height field filtered before differentiation. Mipmaps soften distant ripples.
function makeSlopes(){
  const size=128
  let seed=7241
  let h=Float32Array.from({length:size*size},()=>{
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    return seed/4294967296
  })
  const sample=(i:number,x:number,y:number)=>
    h[((i+x)&127)+(((i>>7)+y)&127)*size]
  for(let k=0;k<4;k++){
    h=h.map((v,i)=>(4*v+sample(i,-1,0)+sample(i,1,0)+sample(i,0,-1)+sample(i,0,1))/8)
  }
  const bytes=new Uint8ClampedArray(size*size*4)
  h.forEach((v,i)=>{
    bytes[4*i]=128+410*(sample(i,1,0)-sample(i,-1,0))
    bytes[4*i+1]=128+410*(sample(i,0,1)-sample(i,0,-1))
    bytes[4*i+2]=255*v
    bytes[4*i+3]=255
  })
  const map=new DataTexture(new Uint8Array(bytes.buffer),size,size)
  map.wrapS=map.wrapT=RepeatWrapping
  map.magFilter=LinearFilter
  map.minFilter=LinearMipmapLinearFilter
  map.generateMipmaps=true
  map.needsUpdate=true
  return map
}
const slopes=makeSlopes()

export function inlandWater(material:MeshStandardMaterial){
  material.color.setRGB(.036,.098,.082)
  material.roughness=.36
  material.metalness=0
  material.onBeforeCompile=shader=>{
    shader.uniforms.uWaterTime=waterTime
    shader.uniforms.uSlopes={value:slopes}
    const varying='varying vec3 vWaterPoint;\n'
    shader.vertexShader=varying+shader.vertexShader.replace('#include <worldpos_vertex>',`
      #include <worldpos_vertex>
      vWaterPoint=(modelMatrix*vec4(transformed,1.)).xyz;
    `)
    shader.fragmentShader=varying+'uniform float uWaterTime; uniform sampler2D uSlopes;\n'+shader.fragmentShader
      .replace('#include <normal_fragment_maps>',`
        #include <normal_fragment_maps>
        vec3 waterView=cameraPosition-vWaterPoint;
        vec2 p=vWaterPoint.xz;
        float t=uWaterTime;
        vec3 swell=texture2D(uSlopes,p*vec2(.058,.109)+t*vec2(.012,-.009)).rgb-.5;
        vec2 smallUV=mat2(.8,.6,-.6,.8)*p*vec2(.129,.24);
        vec2 ripple=texture2D(uSlopes,smallUV+.016*swell.xy+t*vec2(-.017,.023)).rg-.5;
        vec2 slope=vec2(.095,.18)*swell.xy+.13*ripple;
        vec3 waterNormal=normalize(vec3(slope.x,1.,slope.y));
        float surface=step(.95,abs((normal*mat3(viewMatrix)).y));
        normal=mix(normal,mat3(viewMatrix)*waterNormal,surface);
        diffuseColor.rgb*=1.+.42*swell.z;
      `)
      .replace('#include <opaque_fragment>',`
        float facing=clamp(dot(normalize(waterView),waterNormal),0.,1.);
        float fresnel=.02+.35*pow(1.-facing,5.);
        outgoingLight=mix(outgoingLight,vec3(.47,.61,.69),surface*fresnel);
        #include <opaque_fragment>
      `)
  }
}
