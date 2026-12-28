import {build} from 'vite'
import {readFileSync,writeFileSync,copyFileSync,statSync,readdirSync} from 'node:fs'
import {join,basename} from 'node:path'
import {web,work,assets,sha,image} from './prepare.mjs'
import assert from 'node:assert/strict'
const dir=join(work,'site'),cache=join(work,'cache')
const manifest=JSON.parse(readFileSync(join(work,'build.json')))
const aliases=[]
for(const [f,width,q]of [
  ['dual-sky.png',1536,95],['west-visibility.png',1792,91],['west-verge.png',1536,90],
  ['leafy_grass.jpg',512,88],['pebbles.jpg',512,78]
]){
  const target=join(cache,f+'.webp')
  writeFileSync(target,image(readFileSync(join(web,'src',f)),width,q))
  aliases.push({find:'./'+f,replacement:target})
}
for(const f of ['west-glazing.webp','dual-glazing.webp','dual-probes.png','west-probes.png'])
  aliases.push({find:'./'+f,replacement:join(web,'src','west-grain.webp')})
const cfg={
  root:web,base:'./',publicDir:false,configFile:false,resolve:{alias:aliases},
  define:{'import.meta.env.VITE_LITE':'"1"','import.meta.env.VITE_ASSET_BASE':'""'},
  plugins:[{name:'static-walk',transformIndexHtml:html=>html.replace(/<a id="switchMode"[^>]*>[^<]+<\/a>/,'')}],
  build:{outDir:dir,emptyOutDir:true,assetsInlineLimit:2048}
}
await build(cfg)
function publish(f,expected){
  assert(f===basename(f))
  const src=join(assets,f)
  if(expected)assert.equal(sha(readFileSync(src)),expected)
  copyFileSync(src,join(dir,f))
}
publish('campus.bin',manifest.manifest)
for(const [f,,sum]of manifest.parts)publish(f,sum)
for(const f of ['dusk.mp3','three-LICENSE.txt','three-mesh-bvh-LICENSE.txt','meshoptimizer-LICENSE.txt','flag-icons-LICENSE.txt'])publish(f)
for(const f of ['README.md','CREDITS.md'])copyFileSync(join(web,'lite',f),join(dir,f))
writeFileSync(join(dir,'.nojekyll'),'')
const files=readdirSync(dir,{recursive:true,withFileTypes:true}).filter(f=>f.isFile())
let bytes=0
for(const f of files){
  assert(!/evac|glazing|zombie|\.glb|\.mp4|\.wav|\.blend|\.map$/.test(f.name),f.name)
  const path=join(f.parentPath,f.name)
  const len=statSync(path).size
  assert(len<8e6)
  if(/\.(js|html)$/.test(path))assert(!/参考视频|大黄蜂|本地研究|僵尸撤离|NUIST\.blend|dusk\.wav/.test(readFileSync(path,'utf8')),f.name)
  bytes+=len
}
console.log('ready',files.length,'files',bytes,'bytes')
