import * as T from 'three'
import {growsGrass} from './ground'

const leaf=/^(plane_leaves_lod2|PlaneLeaf|ginkgo_leaves_0|hazel_leaves_2|beech_leaves_lod2|juniper_needles_2|garden_pine_needles_lod2|cherry_blossom_1|V9 plum leaves|D10 · 铜色叶篱 leaves)$/
const bark=/^(plane_bark_lod2|PlaneBark|ginkgo_(bark|twig)_0|hazel_bark_2|beech_bark_lod2|juniper_bark_2|pine_bark_lod2|cherry_(bark|twig)_1)$/
const normals=new Set(['plane_bark_lod2','plane_leaves_lod2','ginkgo_bark_0','ginkgo_leaves_0','hazel_bark_2','hazel_leaves_2'])
const decorated=new WeakSet<T.MeshStandardMaterial>()

// Run after westLight/localLight. Preserve the active shader, seasonal tint and layer masks.
export function installPlants(scene:T.Object3D,params:URLSearchParams,loader=new T.TextureLoader()){
  const lawn=params.get('lawnDetail')!=='off',trees=params.get('treeDetail')!=='off'
  if(!lawn&&!trees)return
  const textures=new Map<string,T.Texture>()
  function texture(name:string){
    const found=textures.get(name)
    if(found)return found
    const soil=name==='sparse_grass'
    const url=soil?new URL('./sparse_grass_diff_1k.jpg',import.meta.url):new URL(`./${name}.png`,import.meta.url)
    const map=loader.load(url.href)
    map.flipY=false
    map.wrapS=map.wrapT=T.RepeatWrapping
    map.anisotropy=2
    map.colorSpace=soil?T.SRGBColorSpace:T.NoColorSpace
    textures.set(name,map)
    return map
  }
  function attach(m:T.MeshStandardMaterial){
    if(!m.isMeshStandardMaterial||!m.map||decorated.has(m))return
    const grass=lawn&&growsGrass(m.name),leaves=trees&&leaf.test(m.name)
    if(!grass&&!leaves&&!(trees&&bark.test(m.name)))return
    decorated.add(m)
    const soil=grass?texture('sparse_grass'):null
    if(!grass&&!m.normalMap&&params.get('treeNormals')!=='off'){
      const name=m.name==='ginkgo_twig_0'?'ginkgo_bark_0':m.name
      if(normals.has(name)){
        m.normalMap=texture(name)
        m.normalScale.setScalar(leaves?.24:.49)
      }
    }
    const previous=m.onBeforeCompile,key=m.customProgramCacheKey()
    m.customProgramCacheKey=()=>key+'-vegetation-1-'+(grass?'grass':leaves?'leaf':'bark')
    m.onBeforeCompile=function(shader,renderer){
      previous.call(this,shader,renderer)
      shader.vertexShader='varying vec3 vgData;\n'+shader.vertexShader.replace('#include <project_vertex>',`
        #include <project_vertex>
        vec4 vgPoint=vec4(transformed,1.);
        vec4 vgBase=vec4(0.,0.,0.,1.);
        #ifdef USE_INSTANCING
          vgPoint=instanceMatrix*vgPoint;
          vgBase=instanceMatrix[3];
        #endif
        vec3 vgWorld=(modelMatrix*vgPoint).xyz;
        vec3 vgOrigin=(modelMatrix*vgBase).xyz;
        vgData=${grass?'vgWorld':'vec3(fract(dot(vgOrigin.xz,vec2(.34517,.73183))),vgWorld.y-vgOrigin.y,0.)'};
      `)
      shader.fragmentShader='varying vec3 vgData;\n'+shader.fragmentShader
      if(soil){
        shader.uniforms.vgSoil={value:soil}
        shader.fragmentShader='uniform sampler2D vgSoil;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
          #include <map_fragment>
          vec2 vgUV=mat2(.252,.127,-.127,.252)*vgData.xz;
          vec3 vgEarth=texture2D(vgSoil,vgUV).rgb;
          float vgDry=texture2D(vgSoil,mat2(.115,-.214,.214,.115)*vgUV).r;
          float vgWeight=.11+.27*smoothstep(.052,.25,vgDry);
          diffuseColor.rgb=mix(diffuseColor.rgb*vec3(1.07,.83,.92),vgEarth*vec3(.85,.92,.79),vgWeight);
        `)
      }else{
        shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
          #include <map_fragment>
          diffuseColor.rgb*=mix(vec3(.94,.94,.98),vec3(1.075,1.035,.965),vgData.x);
          ${leaves?'':'diffuseColor.rgb*=mix(.70,1.,smoothstep(.025,.59,vgData.y));'}
        `)
        if(leaves){
          // Mild, light-dependent forward scattering. No self-emission at night.
          shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
            #if NUM_DIR_LIGHTS > 0
              float vgSun=max(0.,dot(directionalLights[0].direction,-normalize(vViewPosition)));
              float vgScatter=vgSun*vgSun;
              outgoingLight+=min(outgoingLight*.23,diffuseColor.rgb*directionalLights[0].color*
                (.008+.084*vgScatter*vgScatter)*vec3(1.,.92,.71));
            #endif
            #include <opaque_fragment>
          `)
          // Gradually compensate reduced mip coverage without blending or changing depth writes.
          shader.fragmentShader=shader.fragmentShader.replace('#include <alphatest_fragment>',`
            #ifdef USE_ALPHATEST
              diffuseColor.a+=.039*smoothstep(32.,126.,vViewPosition.z);
            #endif
            #include <alphatest_fragment>
          `)
        }
      }
    }
    m.needsUpdate=true
  }
  scene.traverse(o=>{
    if(!(o instanceof T.Mesh)||!o.geometry.hasAttribute('uv'))return
    if(Array.isArray(o.material))o.material.forEach(attach)
    else attach(o.material)
  })
}
