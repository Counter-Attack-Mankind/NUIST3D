// Byte-preserving companion to the original GLB. Keep the conventional public model
// for audits, archival readers and clients without WebAssembly.
import {readFileSync,writeFileSync} from 'node:fs'
import {MeshoptEncoder as encoder} from 'meshoptimizer/encoder'
import {MeshoptDecoder as decoder} from 'three/addons/libs/meshopt_decoder.module.js'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
const candidate=process.argv[2]
if(candidate)assert(/^[a-zA-Z0-9]+$/.test(candidate))
const staging=process.argv[3]==='evening'?'evening':'routes'
const dir=fileURLToPath(new URL(candidate?'../.work/'+staging+'/'+candidate+'/public/':'./public/',import.meta.url))
const path=join(dir,'campus.json')
const info=JSON.parse(readFileSync(path,'utf8'))
const glb=readFileSync(join(dir,'campus.glb'))
const ext='EXT_meshopt_compression'
assert.equal(glb.length,info.glbBytes)
assert.equal(glb.readUInt32LE(8),glb.length)
const length=glb.readUInt32LE(12)
const doc=JSON.parse(glb.subarray(20,20+length))
assert.equal(doc.buffers.length,1)
const payload=glb.subarray(28+length)
const attrs=new Map()
const counts={ATTRIBUTES:0,INDICES:0}
for(const a of doc.accessors){
  if(a.bufferView===undefined)continue
  const view=doc.bufferViews[a.bufferView]
  // Preserve sparse views, interleaved data and mixed layouts without recompression.
  if(attrs.has(a.bufferView)||a.sparse||a.byteOffset||view.byteStride){
    attrs.set(a.bufferView,null)
    continue
  }
  const stride=view.byteLength/a.count
  const mode=view.target===34963?'INDICES':'ATTRIBUTES'
  attrs.set(a.bufferView,{stride,count:a.count,mode})
}
await Promise.all([encoder.ready,decoder.ready])
let bytes=0,unpacked=0
const aligned=n=>(n+3)&~3
const target=Buffer.alloc(payload.length)
// Identical binary ranges can be reused without changing the accessors,
// node identity, collision indices or even a single decoded vertex byte.
// A hash is only a lookup key. Always compare bytes before sharing a range.
const written=new Map()
let reused=0,saved=0
function append(b){
  const key=createHash('sha256').update(b).digest('hex')
  const old=written.get(key)
  if(old!==undefined&&old.length===b.length&&target.subarray(old.offset,old.offset+b.length).equals(b)){
    reused++
    saved+=aligned(b.length)
    return old.offset
  }
  const offset=bytes
  target.set(b,offset)
  bytes+=aligned(b.length)
  written.set(key,{offset,length:b.length})
  return offset
}
for(const [i,view] of doc.bufferViews.entries()){
  const start=view.byteOffset??0,raw=payload.subarray(start,start+view.byteLength)
  const attr=attrs.get(i)
  if(attr&&raw.length>=256){
    const {stride,count,mode}=attr
    if(Number.isInteger(stride)&&(mode==='INDICES'?[2,4].includes(stride):stride%4===0&&stride<=256)){
      // A sequence preserves every triangle's starting vertex and its winding.
      const compressed=encoder.encodeGltfBuffer(raw,count,stride,mode,0)
      if(compressed.length+148<raw.length){
        const restored=Buffer.alloc(raw.length)
        decoder.decodeGltfBuffer(restored,count,stride,compressed,mode,'NONE')
        assert.ok(raw.equals(restored),'mismatch in bufferView '+i)
        const byteOffset=append(compressed)
        view.extensions={...view.extensions,[ext]:{buffer:0,byteOffset,byteLength:compressed.length,byteStride:stride,count,mode}}
        view.buffer=1
        view.byteOffset=unpacked
        unpacked+=aligned(raw.length)
        counts[mode]++
        continue
      }
    }
  }
  view.byteOffset=append(raw)
}
assert.ok(counts.ATTRIBUTES&&counts.INDICES)
doc.buffers[0].byteLength=bytes
doc.buffers.push({byteLength:unpacked,extensions:{[ext]:{fallback:true}}})
doc.extensionsUsed=[...(doc.extensionsUsed??[]),ext]
doc.extensionsRequired=[...(doc.extensionsRequired??[]),ext]
const json=Buffer.from(JSON.stringify(doc))
const head=Buffer.alloc(aligned(json.length)+28,32)
glb.copy(head,0,0,20)
head.writeUInt32LE(head.length+bytes,8)
head.writeUInt32LE(aligned(json.length),12)
json.copy(head,20)
head.writeUInt32LE(bytes,head.length-8)
head.writeUInt32LE(0x004e4942,head.length-4)
const packed=join(dir,'campus.meshopt.glb')
writeFileSync(packed,Buffer.concat([head,target.subarray(0,bytes)]))
info.meshoptBytes=head.length+bytes
console.log('Verified meshopt',counts,{reused,saved},info.glbBytes,'->',info.meshoptBytes)
writeFileSync(path,JSON.stringify(info))

