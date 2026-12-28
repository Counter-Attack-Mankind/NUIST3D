// The published campus-lite folder is the only runtime asset source.
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {createHash} from 'node:crypto'
import {readFileSync,readdirSync,copyFileSync,mkdirSync} from 'node:fs'
const here=fileURLToPath(new URL('.',import.meta.url))
const site=resolve(here,'../../campus-lite')
const assets=resolve(site,'assets')
const entries=readdirSync(assets)
function published(name){
  const key=name.startsWith('west-grain')?'west-grain':name
  const matches=entries.filter(n=>n.startsWith(key+'-')&&n.endsWith('.webp'))
  if(matches.length!==1)throw Error('Missing or ambiguous texture '+key)
  return resolve(assets,matches[0])
}
const alias=['dual-sky.png','west-visibility.png','west-verge.png','leafy_grass.jpg','pebbles.jpg','west-grain.webp'].map(f=>({find:'./'+f,replacement:published(f)}))
for(const f of ['west-glazing.webp','dual-glazing.webp','west-probes.png','dual-probes.png'])
  alias.push({find:'./'+f,replacement:published('west-grain')})
const runtime=resolve(here,'node_modules/.nuist/'+createHash('sha256').update(readFileSync(resolve(site,'campus.bin'))).digest('hex').slice(0,16))
mkdirSync(runtime,{recursive:true})
for(const n of readdirSync(site)){
  if(n.endsWith('.bin')||n==='dusk.mp3'||n.endsWith('-LICENSE.txt')||n==='CREDITS.md'||n==='.nojekyll')
    copyFileSync(resolve(site,n),resolve(runtime,n))
}
export default {
  base:'./',publicDir:runtime,resolve:{alias},
  define:{'import.meta.env.VITE_LITE':'"1"','import.meta.env.VITE_ASSET_BASE':'""'},
  server:{host:'127.0.0.1',fs:{allow:[site,resolve(here,'..'),resolve(here,'node_modules')]}},
  build:{
    assetsInlineLimit:2048,
    // The six texture aliases already carry the content hash from campus-lite.
    // Preserve those file names when rebuilding the viewer from this checkout.
    rolldownOptions:{output:{assetFileNames:({names})=>
      names.some(n=>/-[\w-]{8}\.webp$/.test(n))
        ?'assets/[name][extname]':'assets/[name]-[hash][extname]'}}
  }
}
