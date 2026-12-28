import * as T from 'three'
import type {World} from './world'
import {nearGrass} from './vegetation/ground'
import {legacyGrass} from './vegetation/legacy'

export {isLawn} from './vegetation/ground'

export function grass(scene:T.Scene){
  const params=new URLSearchParams(globalThis.location?.search)
  const legacy=params.get('vegetation')==='off'
  const mode=params.get('grass')
  const update=mode==='off'?undefined:legacy||mode==='legacy'?legacyGrass(scene):nearGrass(scene,mode==='low')
  return (p:T.Vector3,world:World,agl:number)=>update?.(p,world,agl)
}
