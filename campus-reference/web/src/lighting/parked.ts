// E12 pilot. Call once on the glTF nodes BEFORE campus.ts makes material buckets.
// Match original glTF mesh names and slots. No persistent numeric IDs.
import type {Object3D, Mesh, MeshStandardMaterial} from 'three'
type Model={nodes:{mesh?:number}[],meshes:{name?:string,primitives:{material?:number}[]}[],materials:{name?:string}[]}
export function isolateParkedPanes(nodes:Object3D[],model:Model){
  const cache=new Map<MeshStandardMaterial,MeshStandardMaterial>()
  let changed=0
  for(const [i,meta] of model.nodes.entries()){
    if(meta.mesh===undefined)continue
    const shape=model.meshes[meta.mesh]
    if(!shape?.name?.includes('停靠轿车'))continue
    const names=shape.primitives.map(p=>p.material===undefined?'':model.materials[p.material]?.name)
    if(!names.includes('D10 rubber')||!names.includes('D10 pane'))continue
    const root=nodes[i]
    if(!root)throw Error('unmatched vehicle '+i)
    // E12 has primitive siblings, no child object nodes on these vehicles.
    const parts=(root as Mesh).isMesh?[root]:root.children
    let slots=0
    for(const part of parts){
      const m=part as Mesh
      if(!m.isMesh||Array.isArray(m.material))continue
      const src=m.material as MeshStandardMaterial
      if(src.name!=='D10 pane'||!src.isMeshStandardMaterial)continue
      let glass=cache.get(src)
      if(!glass){
        glass=src.clone()
        glass.name='ParkedAutoPaneDark'
        glass.userData.surfaceRole='parked-pane'
        glass.emissive.setScalar(0)
        glass.emissiveIntensity=0
        cache.set(src,glass)
      }
      m.material=glass
      slots++
    }
    if(slots!==1)throw Error('Check vehicle pane topology '+i+' slots='+slots)
    changed++
  }
  return {changed,variants:cache.size}
}
