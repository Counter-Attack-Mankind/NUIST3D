import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import type {Index} from '../world'

type Span=[part:number,offset:number,size:number,code:number,count:number,stride:number]
type Data={doc:string,spans:Span[],index:Index,grid:string,parts:[string,number,string][]}

async function fetchBlock(url:string,digest?:string,size?:number){
  const r=await fetch(url,{cache:digest?'default':'no-cache'})
  if(!r.ok)throw Error(url+' '+r.status)
  const data=new Uint8Array(await r.arrayBuffer())
  if(data[0]!==31||data[1]!==139)throw Error('分块压缩格式有误 '+url)
  if(size&&data.length!==size)throw Error('分块长度不符 '+url)
  if(digest&&globalThis.crypto?.subtle){
    const decoded=new Uint8Array(await crypto.subtle.digest('SHA-256',data))
    if(Array.from(decoded,b=>b.toString(16).padStart(2,'0')).join('')!==digest)throw Error('分块校验失败 '+url)
  }
  const out=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Uint8Array(await new Response(out).arrayBuffer())
}

// Decode a single accessor into its final CPU/GPU array. Only the current
// transport block and the final buffer views have to coexist.
function restore(data:Uint8Array,code:number,n:number,stride:number):ArrayBuffer{
  if(code===0)return data.slice().buffer
  if(code===1){
    const out=new Uint8Array(n*stride)
    MeshoptDecoder.decodeGltfBuffer(out,n,stride,data,'TRIANGLES','NONE')
    return out.buffer
  }
  if(code===2){
    const out=new Uint8Array(n*4)
    for(let i=0;i<n;i++){
      out[4*i]=out[4*i+1]=out[4*i+2]=data[i]
      out[4*i+3]=255
    }
    return out.buffer
  }
  const d=code-1,xyz=new Float32Array(n*d),scale=code===4?1/4096:1/2048
  for(let j=0;j<d;j++){
    const column=j*stride*n
    let prev=0
    for(let i=0;i<n;i++){
      let q=data[column+i]
      if(stride>1)q|=data[column+i+n]<<8
      if(stride>2)q|=data[column+i+2*n]<<16
      if(stride>3)q|=data[column+i+3*n]<<24
      prev+=(q>>>1)^-(q&1)
      xyz[i*d+j]=prev*scale
    }
  }
  return xyz.buffer
}

export async function compactScene(base:string,progress:(v:number)=>void){
  const file=await fetchBlock(base+'campus.bin')
  const {doc,spans,parts,index,grid:encoded}=JSON.parse(new TextDecoder().decode(file)) as Data
  const grid=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0)).buffer
  const total=parts.reduce((sum,v)=>sum+v[1],0)
  const views:ArrayBuffer[]=[]
  await MeshoptDecoder.ready
  let current=0,done=0
  async function worker(){
    for(;;){
      const part=current++
      if(part>=parts.length)break
      const [name,size,sha]=parts[part]
      const data=await fetchBlock(base+name,sha,size)
      const seen=new Map<number,ArrayBuffer>()
      for(let i=0;i<spans.length;i++){
        if(spans[i][0]!==part)continue
        const [,off,len,code,n,stride]=spans[i]
        const buffer=seen.get(off)??restore(data.subarray(off,off+len),code,n,stride)
        views[i]=buffer
        seen.set(off,buffer)
      }
      done+=size
      progress(.95*done/total)
    }
  }
  await Promise.all([worker(),worker()])
  const loader=new GLTFLoader().register(()=>({
    name:'NUIST_compact',
    loadBufferView(i){
      if(!views[i])throw Error('缺失几何数据 '+i)
      return Promise.resolve(views[i])
    }
  }))
  const g=await loader.parseAsync(doc,base)
  progress(1)
  return {data:index,grid,g}
}
