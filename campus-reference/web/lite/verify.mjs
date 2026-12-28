// Compare every decoded stream with the source GLB. Meshopt may rotate each
// triangle's first vertex, but must preserve its winding and face order.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {gunzipSync} from 'node:zlib'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {assets,work,open,publicScene,sha} from './prepare.mjs'
const base=open(process.argv[2])
publicScene(base)
const input=base.model,info=JSON.parse(readFileSync(join(work,'build.json')))
const chunk=(name,sum)=>{
  const b=readFileSync(join(assets,name))
  assert.equal(sha(b),sum)
  return gunzipSync(b)
}
const file=JSON.parse(chunk('campus.bin',info.manifest))
assert.deepEqual(file.parts,info.parts)
assert.deepEqual(file.index,base.index)
assert(base.grid.equals(Buffer.from(file.grid,'base64')))
const g=JSON.parse(file.doc)
for(const k of ['nodes','meshes','materials','textures','scenes'])assert.deepEqual(g[k],input[k])
assert.equal(file.spans.length,input.bufferViews.length)
assert.equal(g.accessors.length,input.accessors.length)
const entries=Array.from({length:info.parts.length},()=>[])
const labels=new Map()
for(const m of input.meshes)for(const p of m.primitives){
  labels.set(p.indices,'INDEX')
  for(const [k,i]of Object.entries(p.attributes))labels.set(i,k)
}
const out={vertices:0,triangles:0,views:0,images:0},err={}
for(const [i,a]of input.accessors.entries()){
  const v=a.bufferView,part=file.spans[v][0]
  assert.equal(v,g.accessors[i].bufferView)
  assert.equal(a.count,g.accessors[i].count)
  entries[part].push([v,labels.get(i),a])
}
for(const im of g.images)entries[file.spans[im.bufferView][0]].push([im.bufferView,'image'])
await MeshoptDecoder.ready
for(const [k,[name,,sum]]of file.parts.entries()){
  const bytes=chunk(name,sum)
  for(const [v,type,a]of entries[k]){
    out.views++
    const [,offset,len,code,count,stride]=file.spans[v],b=bytes.subarray(offset,offset+len)
    assert.equal(b.length,len)
    if(type==='image'){
      assert.equal(g.bufferViews[v].byteLength,len)
      assert(b[0]===137||b[0]===255||b.toString('ascii',8,12)==='WEBP')
      out.images++;continue
    }
    const orig=input.bufferViews[v],start=orig.byteOffset||0
    const raw=base.payload.subarray(start,start+orig.byteLength)
    const n=a.count
    let max=err[type]||0
    if(type==='INDEX'){
      assert.equal(n,count)
      const decoded=new Uint8Array(count*stride)
      MeshoptDecoder.decodeGltfBuffer(decoded,n,stride,b,'TRIANGLES','NONE')
      const View=stride===4?Uint32Array:Uint16Array
      const before=new View(raw.buffer,raw.byteOffset,n),after=new View(decoded.buffer)
      for(let j=0;j<n;j+=3){
        const x=before[j],y=before[j+1],z=before[j+2],u=after[j],w=after[j+1],t=after[j+2]
        if(!((x===u&&y===w&&z===t)||(x===w&&y===t&&z===u)||(x===t&&y===u&&z===w)))throw Error('triangle '+[v,j])
      }
      out.triangles+=n/3
    }else if(type==='COLOR_0'){
      for(let j=0;j<n*4;j++){
        const value=code===2?(j%4===3?255:b[j>>2]):b[j]
        max=Math.max(max,Math.abs(raw.readUInt16LE(j*2)/65535-value/255))
      }
      assert(max<=.5/255)
    }else if(type==='NORMAL'){
      for(let j=0;j<n*3;j++)max=Math.max(max,Math.abs(raw.readFloatLE(j*4)-b.readInt8(j)/127))
      assert(max<=.5/127+.00001)
    }else{
      const pos=type==='POSITION',scale=pos?4096:2048,d=pos?3:2
      assert.equal(code,d+1)
      assert.equal(count,n)
      if(pos)out.vertices+=n
      for(let axis=0;axis<d;axis++){
        let value=0
        for(let j=0;j<n;j++){
          let u=0
          for(let t=stride-1;t>=0;t--)u=(u<<8)|b[n*(stride*axis+t)+j]
          value+=(u>>>1)^-(u&1)
          max=Math.max(max,Math.abs(raw.readFloatLE(4*(j*d+axis))-Math.fround(value/scale)))
        }
      }
      assert(max<=.5/scale)
    }
    err[type]=max
  }
}
assert.equal(out.views,g.bufferViews.length)
console.log('Checked',out,'component error',err)
