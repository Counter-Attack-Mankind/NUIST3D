// Local comparisons only. Never switch Vite's public files during validation.
import assert from 'node:assert/strict'
import {connect} from 'node:net'
import {createServer,get} from 'node:http'
import {createReadStream,statSync} from 'node:fs'
export async function staged(tag,folder='dual'){
   if(!tag)return {base:'http://localhost:5173'}
   assert(/^[a-zA-Z0-9]+$/.test(tag))
   assert(['routes','dual','evening'].includes(folder))
   const assets='../.work/'+folder+'/'+tag+'/public/'
   const server=createServer((req,res)=>{
     const name=req.url.split('?')[0].slice(1)
     const compact=folder==='evening'&&tag==='lite'&&/^(atlas|faces|vectors|shade|uv|xyz)-[\da-f]{14}\.bin$/.test(name)
     if(!compact&&!/^campus\.(json|bin|glb|meshopt\.glb)$/.test(name)){
       get('http://localhost:5173'+req.url,r=>{res.writeHead(r.statusCode,r.headers);r.pipe(res)}).on('error',()=>res.writeHead(502).end())
       return}
     const path=assets+name
     res.writeHead(200,{'Content-Length':statSync(path).size,'Content-Type':'application/octet-stream'})
     createReadStream(path).pipe(res)
   })
   server.on('upgrade',(req,socket)=>{
     const upstream=connect(5173,'localhost',()=>{
       upstream.write('GET '+req.url+' HTTP/1.1\r\n'+Object.entries(req.headers).map(([k,v])=>k+': '+v).join('\r\n')+'\r\n\r\n')
       socket.pipe(upstream).pipe(socket)
     })
     upstream.on('error',()=>socket.destroy())
     socket.on('error',()=>upstream.destroy())
     socket.on('close',()=>upstream.destroy())
   })
   await new Promise(resolve=>server.listen(0,'localhost',resolve))
   return {server,base:'http://localhost:'+server.address().port}
}
