import * as T from 'three'
import localSky from './dual-sky.png'
import localAtlas from './dual-glazing.webp'
import localLookup from './dual-probes.png'
import visibility from './west-visibility.png'
import probeLookup from './west-probes.png'
import reflectionAtlas from './west-glazing.webp'
import grain from './west-grain.webp'
import roadMask from './west-verge.png'

const probeSource=`
  uniform sampler2D westProbe;
  uniform sampler2D westGlass;
  vec3 renderProbe(float id, vec2 uv) {
    vec2 tile=vec2(mod(id,8.),floor(id/8.));
    vec2 v=(tile+clamp(uv,vec2(.006,.01),vec2(.994,.99)))/vec2(8.,10.);
    return texture2D(westGlass,vec2(v.x,1.-v.y)).rgb;
  }
`
const reflected=`
  vec3 front=inverseTransformDirection(normal,viewMatrix);
  vec3 toViewer=normalize(cameraPosition-vSite);
  vec3 ray=reflect(-toViewer,front);
  vec4 pair=texture2D(westProbe,plan+vec2(front.x,-front.z)*.007);
  vec2 ids=floor(pair.rg*255.+.5);
  vec2 polar=vec2(.5+atan(ray.x,-ray.z)*.15915494,.5-asin(clamp(ray.y,-1.,1.))*.31830989);
  vec3 image=mix(renderProbe(ids.x,polar),renderProbe(ids.y,polar),pair.b);
  float edge=pow(1.-abs(dot(front,toViewer)),4.);
  float localGlass=fade*pair.a*smoothstep(.45,.81,1.-abs(front.y));
  // Street-level probes have no line of sight to reflections at the top of LIN.
  float high=smoothstep(9.,20.,vSite.y);
  vec3 skyGlass=outgoingLight*.76+vec3(.086,.147,.219)*(.62+.46*edge);
  vec3 streetGlass=outgoingLight*.62+image*(.18+.32*edge);
  outgoingLight=mix(outgoingLight,mix(streetGlass,skyGlass,high),localGlass);
`

// Orthographic sky visibility at 0.15625 m, 640 x 640 m. Keep it linear and single-channel.
// It attenuates diffuse fill near grade only. Moving solar shadows are still rendered in 3D.
const campusReflection=reflected
  .replace('plan+vec2(front.x,-front.z)*.007',
    '(vec2(vSite.x,-vSite.z)+vec2(960.,576.)+vec2(front.x,-front.z)*4.)/vec2(2048.,1152.)')
  .replace('fade*pair.a','pair.a')
  .replace('smoothstep(9.,20.,vSite.y)','smoothstep(12.,32.,heightAbove)')
  // Rays from the upper panes meet a higher skyline than the camera of a street probe.
  .replace('asin(clamp(ray.y,','asin(clamp(ray.y+min(.19,.009*heightAbove),')
  .replace('outgoingLight*.62+image*(.18+.32*edge)',`
    outgoingLight*.69+mix(image,vec3(dot(image,vec3(.2126,.7152,.0722))),.36)
       *vec3(.81,.92,1.08)*(.36+.53*edge)*(1.-.54*smoothstep(.01,.38,-ray.y))
  `)
  .replace('outgoingLight*.76+vec3(.086,.147,.219)*(.62+.46*edge)',
    'outgoingLight*.78+vec3(.065,.117,.18)*(.33+.64*edge+.25*ray.y)')

export async function westLight(materials:T.MeshStandardMaterial[]){
  const params=new URLSearchParams(location.search)
  if(params.get('shade')==='off')return
  const loader=new T.TextureLoader()
  const [map,probe,glass,noise,verge]=await Promise.all([visibility,probeLookup,reflectionAtlas,grain,roadMask].map(url=>loader.loadAsync(url)))
  const withFilm=materials.some(m=>m.name.startsWith('D10 '))&&params.get('daylight')!=='off'
  const [additional,lookup,atlas]=withFilm
    ?await Promise.all([localSky,localLookup,localAtlas].map(url=>loader.loadAsync(url)))
    :[map,probe,glass]
  if(withFilm){
    additional.format=T.RGFormat
    additional.colorSpace=T.NoColorSpace
    additional.anisotropy=4
    lookup.minFilter=lookup.magFilter=T.NearestFilter
    lookup.generateMipmaps=false
    atlas.colorSpace=T.SRGBColorSpace
    atlas.minFilter=T.LinearFilter
    atlas.generateMipmaps=false
  }
  verge.format=T.RedFormat
  verge.colorSpace=T.NoColorSpace
  verge.anisotropy=4
  noise.wrapS=noise.wrapT=T.RepeatWrapping
  noise.colorSpace=T.NoColorSpace
  noise.anisotropy=4
  const overcast=params.get('sky')==='cloud'||(params.has('video')&&!params.has('sky'))
  probe.magFilter=probe.minFilter=T.NearestFilter
  probe.generateMipmaps=false
  probe.colorSpace=T.NoColorSpace
  glass.colorSpace=T.SRGBColorSpace
  glass.minFilter=T.LinearFilter
  glass.generateMipmaps=false
  map.format=T.RedFormat
  map.colorSpace=T.NoColorSpace
  map.anisotropy=4
  for(const mat of materials){
    const leaves=/^(plane_leaves|beech_leaves|hazel_leaves|PlaneLeaf|juniper_needles|V9 plum leaves)/.test(mat.name)
    const bark=/^(plane_bark|PlaneBark|beech_bark)/.test(mat.name)
    const campusGlass=withFilm&&(mat.userData.surfaceRole==='parked-pane'||/^D10 (pane|blue|shade|aqua|frost|roofglass|green pane|gym screen|smoke(\.001)?|copper|pool glass|met glass|reefgreen|coolglass|sxglass|pine glass|lan green|ac (tint|blue|teal|mid)|lin (slate|teal|sky|blue|grey))$/.test(mat.name))
    const windowPane=(campusGlass||/^(NUIST_Glass|V pane|V night|052 Glass)/.test(mat.name))&&params.get('probes')!=='off'
    const local=withFilm&&/^(D10 |P6 · |中苑 · |E5 · |Stone|Asphalt|Walk|Pitch|Lawn|Track|Trim)/.test(mat.name)
    const wear=params.get('weather')==='off'?'':
      withFilm&&/^NUIST_Asphalt(_Aged)?$/.test(mat.name)?'street':
      withFilm&&mat.name==='NUIST_Concrete_Path'?'deck':
      withFilm&&/^D10 (chalk panels|pearl|tile|dressed|porcelain|ivory|chalk|quartz|travertine|shell|slate|slab court|lan wall|lan roof|lan flat|lin stone|rose)$/.test(mat.name)?'stone':
      /^(NUIST_VTarmac|NUIST_VRepair|P8 aggregate)$/.test(mat.name)?'road':
      /^(NUIST_Road_Marking|V yellow|Yellow11)$/.test(mat.name)?'paint':
      /^(NUIST_V(Paint|Block|Stone|Porcelain|BlueStone))$/.test(mat.name)?'walls':
      mat.name==='052 Grass52'?'grass':''
    if(!mat.isMeshStandardMaterial||!(local||leaves||bark||windowPane||/^(NUIST_|V |West |052 Grass52|P8 |W · |Yellow11|中苑 · chalk)/.test(mat.name)))continue
    const original=mat.onBeforeCompile
    const program=mat.customProgramCacheKey()
    mat.customProgramCacheKey=()=>program+'-west-light-v7'+[withFilm,campusGlass,windowPane,bark,leaves,wear,overcast].join('/')
    mat.onBeforeCompile=function(shader,renderer){
      original.call(this,shader,renderer)
      shader.uniforms.westSky={value:map}
      if(withFilm)shader.uniforms.dualSky={value:additional}
      shader.vertexShader='varying vec3 vSite;\n'+shader.vertexShader.replace('#include <project_vertex>',`
        #include <project_vertex>
        vec4 sitePosition=vec4(transformed,1.);
        #ifdef USE_INSTANCING
          sitePosition=instanceMatrix*sitePosition;
        #endif
        vSite=(modelMatrix*sitePosition).xyz;
      `)
      if(withFilm)shader.fragmentShader='uniform sampler2D dualSky;\n'+shader.fragmentShader
      shader.fragmentShader='uniform sampler2D westSky;\nvarying vec3 vSite;\n'+shader.fragmentShader.replace('#include <aomap_fragment>',`
        #include <aomap_fragment>
        vec2 plan=(vec2(vSite.x,-vSite.z)+vec2(1056.,320.))/640.;
        float skyView=texture2D(westSky,plan).r;
        vec2 rim=min(plan,1.-plan);
        float fade=smoothstep(0.,.023,min(rim.x,rim.y))*(1.-smoothstep(-540.,-422.,vSite.x));
        float heightAbove=vSite.y;
        float occ=(1.-skyView)*fade;
        ${withFilm?`
          vec2 xyD=vec2(vSite.x,-vSite.z);
          float eastern=smoothstep(255.,343.,xyD.x);
          vec2 receiver=(xyD-mix(vec2(-140.,-44.),vec2(718.,216.),eastern))/1024.+.5;
          vec2 edgeD=min(receiver,1.-receiver);
          float zone=smoothstep(0.,.024,min(edgeD.x,edgeD.y));
          vec2 lightD=texture2D(dualSky,receiver).rg;
          float localOcc=(1.-mix(lightD.r,lightD.g,eastern))*zone;
          occ=mix(occ,localOcc,zone);
          heightAbove+=10.*eastern;
        `:''}
        float above=smoothstep(.32,4.8,heightAbove);
        float nearGround=1.-smoothstep(.28,.92,heightAbove);
        reflectedLight.indirectDiffuse*=1.-occ*mix(.52,.18,above)*(1.+nearGround*.55);
        reflectedLight.indirectSpecular*=1.-occ*.37;
      `)
      let finish=''
      if(wear){
        shader.uniforms.westNoise={value:noise}
        shader.fragmentShader='uniform sampler2D westNoise;\n'+shader.fragmentShader
        finish=`
          vec2 siteUV=vec2(vSite.x,-vSite.z);
          vec3 grit=texture2D(westNoise,siteUV*.1523).rgb;
          vec3 bed=texture2D(westNoise,mat2(.021,.026,-.026,.021)*siteUV).rgb;
        `
        if(wear==='deck'){
          // Aerial views show light exposed roof membranes above the east courtyards.
          finish+=`
            float roof=smoothstep(12.,16.,heightAbove)*smoothstep(.72,.93,inverseTransformDirection(normal,viewMatrix).y);
            float old=texture2D(westNoise,siteUV*.017).r;
            outgoingLight*=mix(vec3(1.),vec3(1.795,1.787,1.816)*(.79+old*.37+.26*(grit.r-.5)),roof);
          `
        }else if(wear==='street'){
          // Subtle rubber aggregate and patches of polished asphalt, in world metres.
          finish+=`
            float blotch=bed.b*.48+grit.r*.34+grit.g*.18-.5;
            float grainMask=smoothstep(.61,.84,grit.g*.62+bed.g*.38);
            float grazing=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),4.);
            float top=smoothstep(.48,.81,inverseTransformDirection(normal,viewMatrix).y);
            vec3 base=outgoingLight*vec3(1.137,1.072,1.025)*(1.066+.69*blotch-.24*grainMask);
            base+=vec3(.043,.051,.066)*grazing*(1.-occ*.8);
            outgoingLight=mix(outgoingLight,base,top);
          `
        }else if(wear==='stone'){
          finish+=`
            vec3 orientation=inverseTransformDirection(normal,viewMatrix);
            float cap=smoothstep(.62,.91,abs(orientation.y));
            float axis=vSite.x*.963+vSite.z*.889;
            float run=texture2D(westNoise,vec2(axis*.135,heightAbove*.0094)).g;
            float panel=texture2D(westNoise,vec2(axis*.051,heightAbove*.083)).b;
            float kick=(1.-smoothstep(.02,.68,heightAbove+(run-.5)*.19));
            float streak=smoothstep(.53,.89,run)*.138;
            float variation=mix(1.+.23*(panel-.5)-streak-kick*.21,
               1.+.34*(bed.b-.5)+.19*(grit.r-.5),cap);
            outgoingLight*=variation;
          `
        }else if(wear==='road'){
          shader.uniforms.westVerge={value:verge}
          shader.fragmentShader='uniform sampler2D westVerge;\n'+shader.fragmentShader
          // The recording used auto-exposure under a diffuse sky. Lift shaded
          // asphalt without altering the lighting of sunny normal flight.
          finish+=`
            float blemish=grit.r*.28+grit.g*.21+bed.b*.51-.5;
            float scattered=smoothstep(.762,.906,bed.g*.61+grit.g*.39);
            float groundFill=${overcast?'(1.098+.92*occ)':'.96+.21*occ'};
            vec3 asphalt=outgoingLight*(1.+blemish*.51-scattered*.25)*groundFill;
            asphalt+=vec3(.016,.015,.015)*smoothstep(.13,.75,occ);
            float stain=texture2D(westVerge,plan).r;
            float damp=smoothstep(.49,.849,stain+.146*(grit.g-.5))*${overcast?'1.':'0.'};
            float wearZone=clamp(stain*2.32,0.,1.);
            float shadeScale=1.;
            ${overcast?`
              // Adjacent resurfacing types. Blend in metres across junctions, never
              // from camera time. The lake avenue and WY1 are at the same northing.
              float bridge=(1.-smoothstep(-93.,-81.,siteUV.y))*smoothstep(-722.,-685.,siteUV.x);
              float shopLane=smoothstep(236.,251.,siteUV.y)*(1.-smoothstep(-866.,-843.,siteUV.x))*
                  (.59+.41*smoothstep(270.,285.,siteUV.y));
              float westRow=(1.-smoothstep(-43.,-12.,siteUV.y))*(1.-smoothstep(-890.,-810.,siteUV.x));
              float serviceRoad=(1.-smoothstep(6.,18.,abs(siteUV.y+.075*siteUV.x-19.)))
                  *smoothstep(-948.,-914.,siteUV.x)*(1.-smoothstep(-803.,-765.,siteUV.x));
              float fieldRow=(1.-smoothstep(13.,30.,abs(siteUV.x+765.)))
                  *smoothstep(-64.,-47.,siteUV.y)*(1.-smoothstep(40.,64.,siteUV.y));
              float westRim=(1.-smoothstep(-990.,-974.,siteUV.x))*smoothstep(94.,122.,siteUV.y);
              shadeScale=mix(1.119,.806,bridge);
              shadeScale*=1.-.283*shopLane-.217*serviceRoad+.278*westRow+.185*fieldRow+.205*westRim;
            `:''}
            float lip=clamp(wearZone+(grit.g-.5)*.42,0.,1.);
            asphalt*=shadeScale*mix(vec3(1.058),vec3(.741,.708,.676),lip);
            float glancing=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);
            vec3 wetGround=asphalt*.46+vec3(.35,.375,.407)*skyView*glancing;
            asphalt=mix(asphalt,wetGround,damp);
            outgoingLight=mix(outgoingLight,asphalt,fade);
          `
        }else if(wear==='paint'){
          finish+=`
            float chip=smoothstep(.4,.63,grit.g*.56+grit.r*.26+bed.b*.18);
            float mask=(1.-smoothstep(.44,.66,vSite.y))*fade;
            vec3 pigment=mix(outgoingLight,vec3(.114,.112,.113)*(.975-.36*occ),chip*.289+.116);
            ${overcast?`
              // Worn ochre and white paint retain a diffuse return in canopy shade.
              float pale=smoothstep(.24,.52,diffuse.b);
              vec3 lift=mix(vec3(.103,.071,.046),vec3(.193,.182,.173),pale);
              pigment+=lift*(.164+occ)*(.97-.61*chip);
            `:''}
            outgoingLight=mix(outgoingLight,pigment,mask);
          `
        }else if(wear==='walls'){
          finish+=`
            float wall=vSite.x-vSite.z;
            float runoff=texture2D(westNoise,vec2(wall*.087,vSite.y*.006)).g;
            float panel=texture2D(westNoise,vec2(wall*.033,vSite.y*.032)).b;
            float splash=1.-smoothstep(.08,.77,vSite.y+(runoff-.49)*.203);
            float streak=pow(max(0.,runoff-.36),2.)*.173;
            float age=.988+.126*(panel-.5)-streak-splash*.24;
            outgoingLight*=mix(1.,age,fade);
          `
        }else{
          finish+=`
            float patchiness=smoothstep(.34,.644,grit.b*.57+bed.b*.43);
            vec3 tint=mix(vec3(1.21,.904,.816),vec3(1.83,1.127,.898),patchiness);
            outgoingLight*=mix(vec3(1.),tint*mix(.99,1.24,skyView),fade);
          `
        }
      }else if(windowPane&&import.meta.env.VITE_LITE==='1'){
        // Lightweight build uses a procedural horizon, with no reflection photographs or lookup atlas.
        finish=`
          vec3 facing=normalize(inverseTransformDirection(normal,viewMatrix));
          vec3 toEye=normalize(cameraPosition-vSite);
          float y=reflect(-toEye,facing).y;
          vec3 re=mix(vec3(.023,.041,.03),vec3(.091,.157,.215),smoothstep(-.19,.26,y));
          float edge=pow(1.-abs(dot(facing,toEye)),3.);
          outgoingLight=mix(outgoingLight,re,.21+edge*.36);
        `
      }else if(windowPane){
        shader.uniforms.westProbe={value:campusGlass?lookup:probe}
        shader.uniforms.westGlass={value:campusGlass?atlas:glass}
        shader.fragmentShader=probeSource+shader.fragmentShader
        finish=campusGlass?campusReflection:reflected
      }else if(leaves){
        finish=`
          float under=smoothstep(1.7,12.,vSite.y);
          float lum=dot(outgoingLight,vec3(.2126,.7152,.0722));
          vec3 canopy=mix(outgoingLight,vec3(lum),.12)*vec3(.88,.96,1.07);
          outgoingLight=mix(outgoingLight,canopy*mix(.66,.91,under),fade);
          ${withFilm&&!overcast?`
          // Light transmitted through the thin leaf cards, strongest against the sun.
          #if NUM_DIR_LIGHTS > 0
            vec3 towardSun=directionalLights[0].direction;
            float forwardScatter=pow(max(0.,dot(towardSun,-normalize(vViewPosition))),5.);
            float tips=smoothstep(1.5,13.8,heightAbove);
            float translucency=(.072+.52*forwardScatter)*(.27+.73*tips);
            outgoingLight=outgoingLight*mix(vec3(.72,.82,.83),vec3(1.37,1.11,.95),tips)
                         +diffuseColor.rgb*vec3(1.84,1.08,.63)*translucency;
          #endif
          `:''}
        `
      }else if(bark){
        finish=`
          float lum=dot(outgoingLight,vec3(.2126,.7152,.0722));
          vec3 trunk=mix(outgoingLight,vec3(lum),.52)*.78;
          float lime=1.-smoothstep(1.06,1.09,vSite.y+.016*sin(vSite.z*46.));
          trunk=mix(trunk,vec3(.171+lum*.62)*vec3(.99,.97,.95),lime*.617);
          outgoingLight=mix(outgoingLight,trunk,fade);
        `
      }
      if(finish)shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',finish+'\n#include <opaque_fragment>')
    }
  }
}
