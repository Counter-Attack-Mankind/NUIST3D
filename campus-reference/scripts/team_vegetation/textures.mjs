// Offline only. Use the Basis transcoder shipped with the project's three r188.
import {readFileSync as read, writeFileSync, copyFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {crc32, deflateSync} from 'node:zlib'
import {join,resolve} from 'node:path'
import Module from 'node:module'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'

const root=fileURLToPath(new URL('../../',import.meta.url))
const output=join(root,'web/src/vegetation')
const assets=resolve(process.argv[2]??join(root,'assets/realism/sources/assets'))
const libs=resolve(process.argv[3]??join(root,'web/node_modules'),'three/examples/jsm/libs/basis')
const basis=new Module(join(libs,'basis_transcoder.js'))
basis._compile(read(basis.id,'utf8'),basis.id)
const decoder=await basis.exports({wasmBinary:read(join(libs,'basis_transcoder.wasm'))})
decoder.initializeBasis()
const sources=JSON.parse(read(join(root,'assets/central/sources.json')))
const sha=bytes=>createHash('sha256').update(bytes).digest('hex')

function chunk(name,bytes){
  const out=Buffer.alloc(bytes.length+12)
  out.writeUInt32BE(bytes.length)
  out.write(name,4)
  bytes.copy(out,8)
  out.writeUInt32BE(crc32(out.subarray(4,-4)),out.length-4)
  return out
}
function png(bytes){
  const ktx=new decoder.KTX2File(bytes)
  try{
    assert(ktx.startTranscoding())
    let level=0
    while(level+1<ktx.getLevels()&&ktx.getWidth()>>level>256)level++
    const w=ktx.getWidth()>>level,h=ktx.getHeight()>>level
    assert(w<=256&&h<=256)
    const rgba=Buffer.alloc(w*h*4)
    assert(ktx.transcodeImage(rgba,level,0,0,13,0,-1,-1))
    const header=Buffer.alloc(13),rows=Buffer.alloc(h*(4*w+1))
    header.writeUInt32BE(w);header.writeUInt32BE(h,4);header[8]=8;header[9]=6
    for(let i=0;i<h;i++)rgba.copy(rows,1+i*(4*w+1),4*i*w,4*(i+1)*w)
    return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),
      chunk('IDAT',deflateSync(rows)),chunk('IEND',Buffer.alloc(0))])
  }finally{ktx.close();ktx.delete()}
}
for(const key of ['plane-tree','hazel-shrub','ginkgo-tree']){
  const source=sources.find(s=>s.url.includes('/'+key+'/'))
  const glb=read(join(assets,'tevy',key,source.url.split('/').at(-1)))
  assert.equal(sha(glb),source.source_sha256)
  const n=glb.readUInt32LE(12),doc=JSON.parse(glb.subarray(20,20+n)),binary=glb.subarray(28+n)
  assert(doc.extensionsUsed.includes('EXT_meshopt_compression'))
  for(const mat of doc.materials){
    if(!/^(plane|hazel|ginkgo)_(leaves|bark)/.test(mat.name))continue
    const image=doc.textures[mat.normalTexture.index].extensions.KHR_texture_basisu.source
    const view=doc.bufferViews[doc.images[image].bufferView]
    const data=png(binary.subarray(view.byteOffset,view.byteOffset+view.byteLength))
    writeFileSync(join(output,mat.name+'.png'),data)
    console.log(mat.name,data.length,sha(data))
  }
}
const soil=join(assets,'polyhaven/sparse_grass/sparse_grass_diff_1k.jpg')
copyFileSync(soil,join(output,'sparse_grass_diff_1k.jpg'))
console.log('soil',sha(read(soil)))
