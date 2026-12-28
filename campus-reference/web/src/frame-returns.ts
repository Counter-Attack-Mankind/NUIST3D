import * as T from 'three'
import profiles from '../../data/team_surfaces/returns.json'

// Use exact GLB node names, retaining the source mesh, its transforms, collision
// and all E12 indices. The same profiles are applied in Blender by window.py.
export function frameReturns(root:T.Object3D,nodes:T.Object3D[],meta:{nodes:{name?:string}[]},materials:T.MeshStandardMaterial[]){
  const query=new URLSearchParams(location.search)
  if(query.get('returns')==='off'||['road','off'].includes(query.get('surfaces')||''))return 0
  if(meta.nodes.some(n=>n.name?.startsWith('D10.F SF ')))return 0
  let count=0
  for(const {names,finish,quads,label} of profiles){
    const material=materials.find(m=>m.name===finish)
    if(!material)continue
    const pos=new Float32Array(quads.length*12),indices:number[]=[]
    const uv=new Float32Array(quads.length*8)
    for(const [i,q] of quads.entries()){
      pos.set(q,i*12)
      const a=i*4
      indices.push(a,a+1,a+2,a,a+2,a+3)
      for(let j=0;j<4;j++){
        uv[2*(a+j)]=Math.hypot(q[j*3]-q[0],q[j*3+2]-q[2])
        uv[2*(a+j)+1]=q[j*3+1]
      }
    }
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.BufferAttribute(pos,3))
    geo.setAttribute('uv',new T.BufferAttribute(uv,2))
    geo.setIndex(indices)
    geo.computeVertexNormals()
    for(const name of names){
      const node=nodes[meta.nodes.findIndex(n=>n.name===name)]
      if(!node)continue
      const strip=new T.Mesh(geo,material)
      strip.name='D10.F SF '+label
      strip.userData.surfaceSource=name
      strip.userData.collision=false
      strip.matrixAutoUpdate=false
      strip.matrix.copy(root.matrixWorld).invert().multiply(node.matrixWorld)
      root.add(strip)
      strip.updateMatrixWorld(true)
      count++
    }
  }
  return count
}
