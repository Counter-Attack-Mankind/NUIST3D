// Independent readback of the serialized companion. Run after pack.mjs.
import {readFileSync} from 'node:fs'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import assert from 'node:assert/strict'
const tag=process.argv[2]
if(tag)assert(/^[a-z0-9]+$/i.test(tag))
const dir=tag?'../.work/routes/'+tag+'/public/':'public/'
const info=JSON.parse(readFileSync(dir+'campus.json'))
function open(file,n){
  const bytes=readFileSync(dir+file)
  assert.equal(bytes.length,n)
  assert.equal(bytes.readUInt32LE(8),n)
  const len=bytes.readUInt32LE(12)
  const doc=JSON.parse(bytes.subarray(20,20+len))
  assert.equal(bytes.readUInt32LE(24+len),0x004e4942)
  const bin=bytes.subarray(28+len)
  assert.equal(bin.length,bytes.readUInt32LE(20+len))
  function range({buffer,byteOffset=0,byteLength}){
    assert.equal(buffer,0)
    assert(byteOffset>=0&&byteOffset%4===0&&byteLength>0&&byteOffset+byteLength<=bin.length)
    return bin.subarray(byteOffset,byteOffset+byteLength)
  }
  return {doc,range}
}
const raw=open('campus.glb',info.glbBytes),packed=open('campus.meshopt.glb',info.meshoptBytes)
for(const key of ['nodes','meshes','scenes','materials','accessors','images','textures','samplers']){
  assert.deepEqual(raw.doc[key],packed.doc[key],key)
}
assert.equal(raw.doc.bufferViews.length,packed.doc.bufferViews.length)
await MeshoptDecoder.ready
let count=0,decoded=0
for(const [i,v] of packed.doc.bufferViews.entries()){
  const original=raw.range(raw.doc.bufferViews[i])
  assert.equal(v.byteLength,original.length)
  const ext=v.extensions?.EXT_meshopt_compression
  let data
  if(ext){
    assert.equal(ext.count*ext.byteStride,v.byteLength)
    data=Buffer.alloc(v.byteLength)
    MeshoptDecoder.decodeGltfBuffer(data,ext.count,ext.byteStride,packed.range(ext),ext.mode,ext.filter??'NONE')
    count++
  }else data=packed.range(v)
  assert(original.equals(data),'Mismatch at bufferView '+i)
  decoded+=data.length
}
console.log(info.source,{views:raw.doc.bufferViews.length,compressed:count,decoded,packedBytes:info.meshoptBytes})
