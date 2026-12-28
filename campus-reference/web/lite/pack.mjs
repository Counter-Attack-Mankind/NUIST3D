// Compact virtual glTF buffer views. Every part is independently checksummed.
import {writeFileSync} from 'node:fs'
import {join} from 'node:path'
import {gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import {MeshoptEncoder as meshopt} from 'meshoptimizer/encoder'
import {open,setup,work,assets,image,publicScene,sha} from './prepare.mjs'

const state=open(process.argv[2])
publicScene(state)
const {model:g,payload,index,grid}=state
setup()
const raw=v=>payload.subarray(v.byteOffset,v.byteOffset+v.byteLength)
const parts=[],spans=[],info=[],seen=new Map()
let group='',buffers=[],offset=0,bytes=0,virtual=0
function flush(kind){
  if(buffers.length){
    const zipped=gzipSync(Buffer.concat(buffers),{level:9})
    const hash=sha(zipped),name=group+'-'+hash.slice(0,14)+'.bin'
    writeFileSync(join(assets,name),zipped)
    parts.push([name,zipped.length,hash])
    info.push([group,offset,zipped.length])
    bytes+=zipped.length
    buffers=[];offset=0
  }
  group=kind
}
function add(i,data,kind,code,count=0,stride=0){
  if(group!==kind||offset+data.length>16777216)flush(kind)
  const key=kind+code+count+stride+'_'+sha(data)
  if(seen.has(key)){spans[i]=seen.get(key);return}
  const span=[parts.length,offset,data.length,code,count,stride]
  spans[i]=span
  buffers.push(data)
  offset+=data.length
  seen.set(key,span)
}
for(const im of g.images){
  const v=g.bufferViews[im.bufferView],data=raw(v)
  const [w,h]=im.mimeType==='image/png'?[data.readUInt32BE(16),data.readUInt32BE(20)]:[1024,1024]
  const foliage=/leaf|leaves|needles|blossom/i.test(im.name)
  const fabric=/flags/.test(im.name)
  const normal=/normal|nor_gl/i.test(im.name)
  const ground=/Tarmac|pavement|brown_planks|leafy_grass|Granite_Grey|VWalk|asphalt|Wall_Tile/i.test(im.name)
  const size=Math.min(Math.max(w,h),fabric?1024:ground||foliage?512:normal?256:384)
  let out=data
  if(data.length>20000||size<Math.max(w,h)){
    const encoded=image(data,size,normal?88:foliage?86:fabric?91:ground?84:75)
    if(encoded.length<data.length||size<Math.max(w,h)){
      im.mimeType='image/webp';out=encoded
    }
  }
  v.byteLength=out.length
  add(im.bufferView,out,'atlas',0)
}
flush('')
console.log('textures',bytes)
await meshopt.ready
const tags=new Map()
for(const m of g.meshes)for(const p of m.primitives){
  for(const [k,i]of Object.entries(p.attributes))tags.set(i,k)
  tags.set(p.indices,'index')
}
function planar(data,d,scale){
  const n=data.length/d
  const bytes=Buffer.allocUnsafe(n*d*4)
  let size=0,highest=0
  for(let j=0;j<d;j++){
    let prev=0
    for(let i=0;i<n;i++){
      const raw=data[i*d+j]*scale
      const a=Math.round(raw)
      if(!Number.isSafeInteger(a)||Math.abs(a)>1073741823)throw Error('out of range '+raw)
      const diff=(a-prev)|0
      prev=a
      const v=((diff<<1)^(diff>>31))>>>0
      if(v>highest)highest=v
      bytes[size+i]=v
      bytes[size+i+n]=v>>>8
      bytes[size+i+2*n]=v>>>16
      bytes[size+i+3*n]=v>>>24
    }
    size+=n*4
  }
  const planes=highest<256?1:highest<65536?2:highest<16777216?3:4
  for(let j=1;j<d;j++)bytes.copyWithin(j*n*planes,j*n*4,j*n*4+n*planes)
  return [bytes.subarray(0,d*n*planes),planes]
}
for(const name of ['index','NORMAL','COLOR_0','TEXCOORD_0','POSITION']){
  const kind={index:'faces',NORMAL:'vectors',COLOR_0:'shade',TEXCOORD_0:'uv',POSITION:'xyz'}[name]
  for(const [i,a]of g.accessors.entries()){
    if(tags.get(i)!==name)continue
    const vi=a.bufferView,v=g.bufferViews[vi],src=raw(v),n=a.count
    assert(!a.byteOffset&&!a.sparse&&!v.byteStride)
    if(name==='index'){
      const stride=src.length/n
      const packed=meshopt.encodeGltfBuffer(src,n,stride,'TRIANGLES',0)
      add(vi,packed,kind,1,n,stride)
    }else if(name==='NORMAL'){
      const xyz=new Float32Array(src.buffer,src.byteOffset,n*3)
      const unit=Buffer.allocUnsafe(n*3)
      for(let j=0;j<n*3;j++)unit[j]=Math.round(127*xyz[j])
      a.componentType=5120;a.normalized=true
      v.byteLength=n*3
      add(vi,unit,kind,0)
    }else if(name==='COLOR_0'){
      assert(a.componentType===5123&&a.normalized)
      const colors=new Uint16Array(src.buffer,src.byteOffset,n*4),out=Buffer.allocUnsafe(n*4)
      let single=true
      for(let j=0;j<n*4;j++){
        out[j]=Math.round(colors[j]/257)
        if((j%4===3?255:out[j-j%4])!==out[j])single=false
      }
      a.componentType=5121
      v.byteLength=n*4
      if(single){
        for(let j=0;j<n;j++)out[j]=out[4*j]
        add(vi,out.subarray(0,n),kind,2,n)
      }else add(vi,out,kind,0)
    }else{
      const xyz=name==='POSITION'
      const d=xyz?3:2,scale=xyz?4096:2048
      const samples=new Float32Array(src.buffer,src.byteOffset,n*d)
      const [data,planes]=planar(samples,d,scale)
      if(xyz)for(const key of ['min','max'])a[key]=a[key].map(x=>Math.round(x*scale)/scale)
      add(vi,data,kind,d+1,n,planes)
    }
  }
  flush('')
  console.log(kind,info.filter(e=>e[0]===kind).reduce((a,v)=>a+v[2],0))
}
for(const [i,v]of g.bufferViews.entries()){
  assert(spans[i])
  v.byteOffset=virtual
  virtual+=(v.byteLength+3)&~3
}
g.buffers=[{byteLength:virtual}]
const doc=JSON.stringify(g)
assert(!/大黄蜂|本地研究|校徽|校标|胸像|涂长望先生|竺可桢先生/.test(doc))
const manifest=gzipSync(JSON.stringify({doc,spans,index,grid:grid.toString('base64'),parts}),{level:9})
writeFileSync(join(assets,'campus.bin'),manifest)
bytes+=manifest.length
writeFileSync(join(work,'build.json'),JSON.stringify({parts,manifest:sha(manifest),bytes,virtual,info,source:index.source},null,2))
console.log('manifest',manifest.length,'parts',parts.length,'transfer',bytes,'array buffers',virtual)
