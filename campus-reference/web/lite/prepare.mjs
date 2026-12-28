// Only generated mesh data, licensed textures and original audio enter the static build.
import {readFileSync,writeFileSync,existsSync,mkdirSync,copyFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {spawnSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
export const web=fileURLToPath(new URL('../',import.meta.url))
export const work=join(web,'../.work/evening/lite')
export const assets=join(work,'public')
const cache=join(work,'cache')
for(const p of [work,assets,cache])mkdirSync(p,{recursive:true})
export const sha=data=>createHash('sha256').update(data).digest('hex')
const ffmpeg=process.env.FFMPEG||join(web,'../.work/film/tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe')
export function image(data,size,q){
  const id=sha(data)+'-'+size+'-'+q+'.webp',file=join(cache,id)
  if(!existsSync(file)){
    const args=['-loglevel','error','-i','pipe:0','-vf',
      'scale='+size+':'+size+':force_original_aspect_ratio=decrease:flags=lanczos',
      '-frames:v','1','-codec:v','libwebp','-quality',String(q),'-compression_level','5','-f','webp','pipe:1']
    const r=spawnSync(ffmpeg,args,{input:data,windowsHide:true,maxBuffer:16777216})
    if(r.error)throw r.error
    if(r.status)throw Error(r.stderr.toString())
    assert.equal(r.stdout.toString('ascii',8,12),'WEBP')
    writeFileSync(file,r.stdout)
  }
  return readFileSync(file)
}
export function setup(){
  for(const f of ['dusk.mp3','three-LICENSE.txt','three-mesh-bvh-LICENSE.txt','meshoptimizer-LICENSE.txt','flag-icons-LICENSE.txt'])
    copyFileSync(join(web,'public',f),join(assets,f))
  // Visibility maps use linear channels and lookup grids encode integer IDs.
  // Keep lookup grids lossless. Remove the local reflection atlases from the public variant.
  for(const [f,size,q]of [['pebbles.jpg',512,78],['leafy_grass.jpg',512,88]]){
    const content=image(readFileSync(join(web,'src',f)),size,q)
    writeFileSync(join(cache,f+'.webp'),content)
  }
}
export function open(candidate){
  assert(!candidate||/^[a-z0-9]+$/i.test(candidate))
  const dir=candidate?join(web,'../.work/evening',candidate,'public'):join(web,'public')
  const src=readFileSync(join(dir,'campus.glb')),size=src.readUInt32LE(12)
  const model=JSON.parse(src.subarray(20,size+20)),payload=src.subarray(size+28)
  const index=JSON.parse(readFileSync(join(dir,'campus.json')))
  const grid=readFileSync(join(dir,'campus.bin'))
  assert.equal(index.glbBytes,src.length)
  assert.equal(index.boundsHash,sha(grid))
  return {model,payload,index,grid}
}

export function publicScene(input){
  const {model:g,index,grid}=input
  const ids=new Map(),nodes=[],skipped=[]
  const omit=/大黄蜂|先生像|涂长望先生|九组人物体量|胸像|南京信息工程大学|校名字背|校徽|心形标识|^SIG-(CC|CW[34])|E5 · 题字 (?:NUIST|[南京信息工程大学校区])$|^楼名 · (?:NUIST|[南京信息工程大学])$/
  for(const [i,n]of g.nodes.entries()){
    if(omit.test(n.name)){skipped.push(n.name);continue}
    ids.set(i,nodes.length);nodes.push(n)
  }
  const remap=arr=>arr.filter(i=>ids.has(i)).map(i=>ids.get(i))
  for(const scene of g.scenes)scene.nodes=remap(scene.nodes)
  g.nodes=nodes
  const used=(key)=>{
    const src=g[key],seen=new Map(),out=g[key]=[]
    return i=>{
      if(!seen.has(i)){assert(src[i]);seen.set(i,out.length);out.push(src[i])}
      return seen.get(i)
    }
  }
  const mesh=used('meshes'),mat=used('materials'),tex=used('textures'),pic=used('images'),accessor=used('accessors'),view=used('bufferViews')
  for(const n of nodes){
    if(n.children)n.children=remap(n.children)
    n.mesh=mesh(n.mesh)
  }
  for(const m of g.meshes)for(const p of m.primitives){
    p.material=mat(p.material)
    const material=g.materials[p.material]
    // Untextured solids need no UV stream except for runtime grass and the basin.
    if(!JSON.stringify(material).includes('Texture')&&!/Grass|草|lawn|garden|Water|石|wood|wooden|tile|leaves|bark|turf|walk|pavement|asphalt|tarmac|stone/i.test(material.name))delete p.attributes.TEXCOORD_0
    for(const name of Object.keys(p.attributes))p.attributes[name]=accessor(p.attributes[name])
    p.indices=accessor(p.indices)
  }
  function textures(node){
    for(const [k,v]of Object.entries(node)){
      if(k.endsWith('Texture')&&v.index!==undefined)v.index=tex(v.index)
      else if(v&&typeof v==='object'&&!Array.isArray(v))textures(v)
    }
  }
  g.materials.forEach(textures)
  for(const t of g.textures)t.source=pic(t.source)
  for(const a of [...g.accessors,...g.images])a.bufferView=view(a.bufferView)
  assert(!g.images.some(o=>/logo|校标|徽/i.test(o.name)))
  assert(!g.materials.some(o=>/本地研究|校标/.test(o.name)))
  assert(!g.meshes.some(o=>omit.test(o.name)))
  assert(!g.nodes.some(o=>omit.test(o.name)))
  const bounds=[],active=[]
  for(const [i,[n,label,id]]of index.nodes.entries()){
    if(!ids.has(n))continue
    const j=ids.get(n)
    assert.equal(g.nodes[j].name,label)
    active.push([j,label,id]);bounds.push(grid.subarray(24*i,24*i+24))
  }
  input.grid=Buffer.concat(bounds)
  index.nodes=active;index.boundsHash=sha(input.grid)
  delete index.meshoptBytes;delete index.glbBytes
  writeFileSync(join(work,'omitted.json'),JSON.stringify(skipped,null,2))
  console.log('Active scene',g.nodes.length,g.meshes.length,g.images.length,'omitted',skipped.length)
}
