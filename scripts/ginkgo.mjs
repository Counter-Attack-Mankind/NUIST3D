import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import {MeshoptDecoder} from '../web/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js'
import Module from 'node:module'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'

// Run from repo root with Tevy v1 LOD0 as argv[2]. No runtime decoder dependencies.
const glb=fs.readFileSync(process.argv[2])
if(createHash('sha256').update(glb).digest('hex')!=='90e12309f917844ca7b1ee3bdf9866527396650b5dd5baf963c8f88daa6114cd')throw Error('Expected Tevy Ginkgo Tree v1 LOD0')
const n=glb.readUInt32LE(12),doc=JSON.parse(glb.subarray(20,20+n)),binary=glb.subarray(n+28)
const folder=fileURLToPath(new URL('../web/node_modules/three/examples/jsm/libs/basis/',import.meta.url))
const basis=new Module(folder+'basis_transcoder.js')
basis._compile(fs.readFileSync(folder+'basis_transcoder.js','utf8'),basis.id)
const decoder=await basis.exports({wasmBinary:fs.readFileSync(folder+'basis_transcoder.wasm')})
decoder.initializeBasis()
await MeshoptDecoder.ready
function pngChunk(type,data){
 const buf=Buffer.alloc(12+data.length)
 buf.writeUInt32BE(data.length);buf.write(type,4);data.copy(buf,8)
 buf.writeUInt32BE(crc32(buf.subarray(4,-4)),buf.length-4)
 return buf
}
function colorPNG(data){
 const file=new decoder.KTX2File(data)
 const w=file.getWidth(),h=file.getHeight(),rgba=Buffer.alloc(w*h*4)
 if(!file.startTranscoding()||!file.transcodeImage(rgba,0,0,0,13,0,-1,-1))throw Error('KTX2')
 file.close();file.delete()
 const header=Buffer.alloc(13),rows=Buffer.alloc(h*(4*w+1))
 header.writeUInt32BE(w);header.writeUInt32BE(h,4);header[8]=8;header[9]=6
 for(let i=0;i<h;i++)rgba.copy(rows,1+i*(4*w+1),4*i*w,4*(i+1)*w)
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),pngChunk('IHDR',header),pngChunk('IDAT',deflateSync(rows)),pngChunk('IEND',Buffer.alloc(0))])
}
const parts=[]
let offset=0
function append(bytes){
 const pad=(-bytes.length)&3
 parts.push(bytes,Buffer.alloc(pad))
 const view={buffer:0,byteOffset:offset,byteLength:bytes.length}
 offset+=bytes.length+pad
 return view
}
const read=v=>binary.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength)
for(const mat of doc.materials){
 delete mat.normalTexture;delete mat.occlusionTexture;delete mat.pbrMetallicRoughness.metallicRoughnessTexture
}
const views=doc.bufferViews,images=[]
doc.bufferViews=views.map(v=>{
 const x=v.extensions?.EXT_meshopt_compression
 if(!x)return {buffer:0,byteOffset:0,byteLength:4}
 const b=Buffer.alloc(v.byteLength)
 MeshoptDecoder.decodeGltfBuffer(b,x.count,x.byteStride,read(x),x.mode,x.filter)
 return {...append(b),byteStride:v.byteStride,target:v.target}
})
const textures=[]
for(const mat of doc.materials){
 const t=mat.pbrMetallicRoughness.baseColorTexture
 if(!t)continue
 const src=doc.images[doc.textures[t.index].extensions.KHR_texture_basisu.source]
 const png=colorPNG(read(views[src.bufferView]))
 t.index=textures.length
 textures.push({source:images.length})
 images.push({mimeType:'image/png',bufferView:doc.bufferViews.length})
 doc.bufferViews.push(append(png))
}
doc.textures=textures;doc.images=images
doc.buffers=[{byteLength:offset}]
for(const k of ['extensionsUsed','extensionsRequired'])doc[k]=doc[k].filter(x=>!['EXT_meshopt_compression','KHR_texture_basisu'].includes(x))
const json=Buffer.from(JSON.stringify(doc))
const j=(json.length+3)&~3
const header=Buffer.alloc(28+j,32)
header.write('glTF');header.writeUInt32LE(2,4);header.writeUInt32LE(header.length+offset,8)
header.writeUInt32LE(j,12);header.write('JSON',16);json.copy(header,20)
header.writeUInt32LE(offset,20+j);header.write('BIN\0',24+j)
fs.writeFileSync('assets/central/ginkgo-tree.glb',Buffer.concat([header,...parts]))
