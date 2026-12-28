import assert from 'node:assert/strict'
import {Scene,Vector3,Vector4} from 'three'
import {Climate,randomStream} from '../../src/weather/simulation.ts'
import {localRain,rainHeights} from '../../src/weather/drops.ts'

const create=query=>new Climate(new URLSearchParams(query))
const close=(actual,expected)=>assert(Math.abs(actual-expected)<1e-8,actual+' != '+expected)
const defaultSky=create()
assert.equal(defaultSky.animate,true)
assert.equal(defaultSky.daySeconds,1200)
defaultSky.advance(300)
close(defaultSky.hour,19)
for(const day of [300,24/.044,600,1200,2400,86400]){
  const c=create('weather=cloud&daySeconds='+day)
  assert(!c.autoWeather&&c.animate)
  c.hour=21
  c.advance(day/4)
  close(c.hour,3)
  c.animate=false
  c.advance(10)
  close(c.hour,3)
}
for(const key of ['pose','route','video','photo','film']){
  const c=create(key+'=1')
  assert(!c.animate&&!c.autoWeather)
}
const fixed=create('time=night')
assert(fixed.autoWeather&&!fixed.animate)
fixed.advance(300)
assert.equal(fixed.hour,21)
const c=create('weather=sun')
for(const bad of [0,-1,Infinity,NaN])c.advance(bad)
assert.equal(c.hour,13)
assert.equal(c.wetness,0)
assert.equal(c.puddleDepth,0)
const water=()=>[c.weather,c.rainRate,c.wetness,c.puddleDepth]
const stages=[water()]
c.weather='drizzle'
c.advance(5)
assert(c.wet&&c.wetness>0&&!c.puddleDepth)
stages.push(water())
c.weather='rain'
c.advance(40)
assert(c.puddleDepth>0&&c.wetness===1)
stages.push(water())
c.weather='sun'
assert(!c.wet&&c.puddleDepth>0&&c.wetness===1)
stages.push(water())
c.advance(60)
assert(!c.puddleDepth&&c.wetness>0&&c.wetness<1)
stages.push(water())
c.advance(60)
assert.equal(c.wetness,0)
stages.push(water())
console.log('water',stages)

function history(seed,fps,mode=''){
  const state=create('seed='+seed+mode)
  const rows=[]
  for(let i=1;i<=2400;i++){
    for(let j=0;j<fps;j++)state.advance(1/fps)
    assert(state.puddleDepth<=state.wetness&&state.wetness<=1&&state.puddleDepth>=0)
    if(state.weather!==rows.at(-1)?.[1]||state.strike.id!==rows.at(-1)?.[2])
      rows.push([i,state.weather,state.strike.id,state.strike.angle])
  }
  close(state.hour,13)
  return [rows,state.thunder,state.wetness,state.puddleDepth]
}
const record=history(42,30)
assert.deepEqual(history(42,120),record)
assert.deepEqual(history(42,1),record)
assert.notDeepEqual(history(43,30),record)
assert.deepEqual(history(42,60,'&weather=storm'),history(42,30,'&weather=storm'))
assert(history(42,1,'&weather=storm')[1]>0)
console.log('48h [seconds, front, bolt, angle]',record[0])

function rainfall(covered){
  const scene=new Scene(),p=new Vector3(1,1.7,2)
  const events=Array.from({length:8},()=>new Vector4(0,0,1,0))
  const world={surface:(x,z,y,water,n)=>{n.set(0,1,0);return {height:0,material:'asphalt'}},occluded:()=>covered}
  const step=localRain(scene,events,randomStream(14))
  for(let i=0;i<60;i++)step(1/60,p,world,1,.3,1)
  const seen=events.filter(v=>v.w>0).map(v=>v.toArray())
  assert.equal(seen.length>0,!covered)
  for(let i=0;i<60;i++)step(1/60,p,world,0,.3,1)
  assert(events.every(v=>v.w===0))
  assert(!scene.children[0].visible)
  return seen
}
assert.deepEqual(rainfall(false),rainfall(false))
rainfall(true)
const grid=rainHeights()
let count=0
for(let i=0;i<20;i++)grid.update(new Vector3(),{ground:()=>{count++;return 42}})
assert.equal(count,64)
assert(grid.texture.image.data.every(v=>v===42))
console.log('weather regression OK')
