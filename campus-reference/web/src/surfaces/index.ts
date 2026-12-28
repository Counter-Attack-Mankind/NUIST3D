import * as T from 'three'

type Model={
  nodes:{name?:string,mesh?:number}[]
  meshes:{name?:string,primitives:{material?:number}[]}[]
  materials:{name?:string}[]
}
type Mode='all'|'road'|'wall'|'off'
function selection():Mode{
  const mode=new URLSearchParams(globalThis.location?.search).get('surfaces')
  return mode==='off'||mode==='wall'||mode==='road'?mode:'all'
}

// Run before batching. Both variants of the E12 scene use different node IDs.
// Never edit D10 pane (also used on cars), chalk (facades), or lin slate in place.
export function isolateEntranceGlass(nodes:T.Object3D[],doc:Model,mode=selection()){
  const copies=new Map<T.MeshStandardMaterial,T.MeshStandardMaterial>()
  const stats={canopy:0,door:0,white:0}
  if(mode==='off')return stats
  for(const [i,node] of doc.nodes.entries()){
    if(node.mesh===undefined)continue
    const mesh=doc.meshes[node.mesh]
    const entry=mode!=='road'&&mesh?.name==='E12 · 文园九十幢 · 白框玻璃门与六级台阶'&&
      (node.name==='WY9-10 · 西门与三级台阶'||node.name==='WY9-10-stairs')
    const paint=mode!=='wall'&&(node.name==='交通 · 斑马线'||node.name==='交通 · 边缘白线')
    if(!entry&&!paint)continue
    const root=nodes[i] as T.Mesh
    if(!root||!mesh)continue
    const slots=mesh.primitives.map(p=>p.material===undefined?'':doc.materials[p.material]?.name)
    for(const part of root.isMesh?[root]:root.children){
      const obj=part as T.Mesh
      if(!obj.isMesh||Array.isArray(obj.material))continue
      const m=obj.material as T.MeshStandardMaterial
      if(!m.isMeshStandardMaterial||!slots.includes(m.name)||m.userData.surfaceRole)continue
      const role=entry?(m.name==='D10 pane'?'canopy':m.name==='D10 lin slate'?'door':null)
        :m.name==='中苑 · chalk'?'white':null
      if(!role)continue
      let copy=copies.get(m)
      if(!copy){
        copy=m.clone()
        copy.userData.surfaceRole=role
        copy.name=role==='white'?'NUIST_Road_Marking':'WY9-10 '+role
        if(role!=='white'){
          copy.emissive.setScalar(0)
          copy.emissiveIntensity=0
          copy.envMapIntensity=1.45
        }
        copies.set(m,copy)
      }
      obj.material=copy
      stats[role]++
    }
  }
  return stats
}

const finishes={
  asphalt:['NUIST_VTarmac','NUIST_Asphalt_Aged','NUIST_Asphalt','West asphalt','NUIST_VRepair','P8 aggregate'],
  stone:['NUIST_VWalk','NUIST_Granite_Pavement','NUIST_Paving_Block','NUIST_Kerbstone','West pavement','NUIST_Concrete_Path'],
  paint:['NUIST_Road_Marking','Yellow11','V yellow','D10 lane ochre'],
  wall:['NUIST_Wall_Concrete','NUIST_Wall_Ivory','NUIST_Wall_Tile','NUIST_VPaint','NUIST_VPorcelain',
    'NUIST_VBlock','D10 chalk panels','D10 pearl','D10 porcelain','D10 dressed','D10 tile','D10 ivory',
    'D10 chalk','D10 lin stone','中苑 · plaster','中苑 · brick','E5 · 浅色面砖','E5 · 暖红外墙砖']
}
type Finish=keyof typeof finishes
const groups=new Map<string,Finish>()
for(const key of Object.keys(finishes) as Finish[])for(const name of finishes[key])groups.set(name,key)

// Periodic centred differences in RG. B stores grit, A stores smooth mineral variation.
// One shared linear, mipmapped 128² tile. No downloads or per-frame updates.
function mineral(){
  const side=128,bytes=new Uint8Array(side*side*4)
  let seed=4357
  for(let i=2;i<bytes.length;i+=4){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    bytes[i]=seed>>>24
  }
  const grain=(x:number,y:number)=>bytes[((y&127)*side+(x&127))*4+2]
  const smooth=(t:number)=>t*t*(3-2*t)
  for(let y=0;y<side;y++)for(let x=0;x<side;x++){
    const p=(y*side+x)*4
    bytes[p]=128+((grain(x-1,y)-grain(x+1,y))>>1)
    bytes[p+1]=128+((grain(x,y-1)-grain(x,y+1))>>1)
    const u=x>>4,v=y>>4,a=smooth((x&15)/16),b=smooth((y&15)/16)
    const row=(j:number)=>grain(u,j&7)*(1-a)+grain((u+1)&7,j&7)*a
    bytes[p+3]=Math.round(row(v)*(1-b)+row(v+1)*b)
  }
  const map=new T.DataTexture(bytes,side,side,T.RGBAFormat)
  map.wrapS=map.wrapT=T.RepeatWrapping
  map.magFilter=T.LinearFilter
  map.minFilter=T.LinearMipmapLinearFilter
  map.generateMipmaps=map.needsUpdate=true
  return map
}

type Shader=Parameters<T.MeshStandardMaterial['onBeforeCompile']>[0]
function layer(shader:Shader,kind:Finish,tile:T.DataTexture){
  const marker='#include <normal_fragment_maps>'
  if(!shader.fragmentShader.includes(marker))return
  const wall=kind==='wall',paint=kind==='paint'
  const amp={asphalt:'.135',paint:'.061',stone:'.083',wall:'.059'}[kind]
  const wet=!wall&&shader.uniforms.eWater!==undefined
  // Reuse the preceding lighting hooks when present, including their instance transforms.
  let point=['ePosition','vSite'].find(name=>shader.fragmentShader.includes('varying vec3 '+name+';'))
  if(!point){
    point='sfPosition'
    shader.vertexShader='varying vec3 sfPosition;\n'+shader.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      vec4 sfVertex=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        sfVertex=instanceMatrix*sfVertex;
      #endif
      sfPosition=(modelMatrix*sfVertex).xyz;
    `)
    shader.fragmentShader='varying vec3 sfPosition;\n'+shader.fragmentShader
  }
  shader.uniforms.sfMineral={value:tile}
  shader.fragmentShader='uniform sampler2D sfMineral;\n'+shader.fragmentShader.replace(marker,`
    ${marker}
    {
      vec3 sfP=${point};
      vec3 sfN=inverseTransformDirection(nonPerturbedNormal,viewMatrix);
      ${wall?`
        vec2 sfAxis=vec2(-sfN.z,sfN.x);
        vec2 sfUV=vec2(dot(sfP.xz,sfAxis),sfP.y);
        float sfMask=1.-smoothstep(.24,.69,abs(sfN.y));
      `:`
        vec2 sfUV=sfP.xz;
        float sfMask=smoothstep(.52,.96,sfN.y);
      `}
      float sfRange=dot(vViewPosition,vViewPosition);
      float sfClose=1.-smoothstep(36.,625.,sfRange);
      float sfDetail=sfMask*(1.-smoothstep(900.,6400.,sfRange));
      vec4 sfGrain=texture2D(sfMineral,sfUV*${wall?'2.27':'1.71'});
      vec4 sfPatch=texture2D(sfMineral,mat2(.061,.042,-.042,.061)*sfUV);
      float sfFine=(sfGrain.b-.5)*sfClose;
      float sfTone=sfPatch.a-.5;
      float sfWet=${wet?'eWater.y':'0.'};
      float sfBump=${amp}*sfClose*sfMask*(1.-.46*sfWet);
      vec2 sfSlope=(sfGrain.rg*2.-1.)*sfBump;
      vec3 sfGradient=${wall?'vec3(sfSlope.x*sfAxis.x,sfSlope.y,sfSlope.x*sfAxis.y)':'vec3(sfSlope.x,0.,sfSlope.y)'};
      normal=normalize(normal+mat3(viewMatrix)*sfGradient);
      roughnessFactor=clamp(roughnessFactor+sfDetail*(.14*sfFine+.106*sfTone-.082*sfWet),.045,1.);
      ${paint?`
        float sfChip=smoothstep(.18,.44,sfFine+sfTone*.37)*sfClose;
        diffuseColor.rgb*=1.-sfDetail*(.67*sfChip+.065*(sfTone+.5));
      `:`
        diffuseColor.rgb*=1.+sfDetail*(${wall?'.13':'.21'}*sfFine+${wall?'.11':'.159'}*sfTone);
      `}
    }
  `)
}

const installed=new WeakSet<T.MeshStandardMaterial>()
// Call after westLight + localLight, before the first frame.
export function installSurfaces(active:Iterable<T.MeshStandardMaterial>,mode=selection()){
  const result={mode,asphalt:0,paint:0,stone:0,wall:0,textureBytes:0}
  if(mode==='off')return result
  let tile:T.DataTexture|undefined
  for(const m of active){
    const kind=groups.get(m.name)
    if(!kind||installed.has(m)||m.transparent||!m.isMeshStandardMaterial)continue
    if(mode!=='all'&&mode!==(kind==='wall'?'wall':'road'))continue
    // Full GLB ORM blue is identically zero. Lossy WebP introduces a 0..15/255 residue.
    if(m.name==='NUIST_VTarmac'&&m.metalnessMap)m.metalness=0
    const previous=m.onBeforeCompile,key=m.customProgramCacheKey()
    const texture=tile??=mineral()
    m.onBeforeCompile=function(shader,renderer){
      previous.call(this,shader,renderer)
      layer(shader,kind,texture)
    }
    m.customProgramCacheKey=()=>key+'-nuist-finish-1-'+kind
    m.needsUpdate=true
    installed.add(m)
    result[kind]++
  }
  if(tile)result.textureBytes=87380
  return result
}
