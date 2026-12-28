import {createServer} from 'node:http'
import {createReadStream,existsSync,statSync} from 'node:fs'
import {join,extname} from 'node:path'
import {work} from './prepare.mjs'
const base='/NUIST3D/',root=join(work,'site')
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.webp':'image/webp','.mp3':'audio/mpeg','.txt':'text/plain; charset=utf-8'}
createServer((req,res)=>{
  const path=(req.url||'').split('?')[0]
  const rel=path.slice(base.length)||'index.html'
  if(path==='/'||path===base.slice(0,-1))return res.writeHead(302,{Location:base}).end()
  if(!path.startsWith(base)||! /^(?:assets\/)?[\w.\-]+$/.test(rel)||rel.includes('..'))return res.writeHead(404).end()
  const file=join(root,rel)
  if(!existsSync(file)||!statSync(file).isFile())return res.writeHead(404).end()
  res.writeHead(200,{'Content-Length':statSync(file).size,'Content-Type':types[extname(file)]||'application/octet-stream'})
  createReadStream(file).pipe(res)
}).listen(5186,'127.0.0.1',()=>console.log('http://127.0.0.1:5186/NUIST3D/'))
