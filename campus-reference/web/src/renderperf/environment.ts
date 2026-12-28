import {
  DataTexture, DataUtils, EquirectangularReflectionMapping, HalfFloatType,
  LinearFilter, LinearSRGBColorSpace, PMREMGenerator, RepeatWrapping, RGBAFormat,
  type Scene, type WebGLCubeRenderTarget, type WebGLRenderer
} from 'three'
import { clear, overcast } from './sky'

// The 16 x 8 samples cover the upper hemisphere. The lower hemisphere is
// deliberately neutral ground bounce, not an upside-down image of the sky.
function prefilter(pm: PMREMGenerator, sky: number[][]) {
  const pixels = new Uint16Array(16 * 16 * 4)
  const ground = [.15, .144, .132]
  let i = 0
  for (let y = 0; y < 16; y++) {
    for (let x = 0; x < 16; x++) {
      for (let c = 0; c < 3; c++) {
        pixels[i++] = DataUtils.toHalfFloat(y < 8 ? ground[c] : sky[15-y][3*x+c])
      }
      pixels[i++] = DataUtils.toHalfFloat(1)
    }
  }
  const map = new DataTexture(pixels, 16, 16, RGBAFormat, HalfFloatType)
  map.mapping = EquirectangularReflectionMapping
  map.magFilter = map.minFilter = LinearFilter
  map.wrapS = RepeatWrapping
  map.colorSpace = LinearSRGBColorSpace
  map.needsUpdate = true
  try { return pm.fromEquirectangular(map) }
  finally { map.dispose() }
}

/** Build both probes before gameplay. The visible Sky remains procedural. */
export function prepareEnvironment(renderer: WebGLRenderer, scene: Scene, cloudy = false) {
  const pm = new PMREMGenerator(renderer)
  const cache: WebGLCubeRenderTarget[] = []
  try {
    cache.push(prefilter(pm, clear))
    cache.push(prefilter(pm, overcast))
  } catch (error) {
    for (const target of cache) target.dispose()
    throw error
  } finally {
    pm.dispose()
  }
  let current = Number(cloudy)
  scene.environment = cache[current].texture
  scene.environmentIntensity = .035
  return {
    // Hysteresis prevents repeated swaps when cloud cover hovers at the boundary.
    select(cloud: number) {
      if (!cache.length || (current ? cloud >= .44 : cloud <= .56)) return
      current = 1 - current
      scene.environment = cache[current].texture
    },
    dispose() {
      for (const target of cache) {
        if (scene.environment === target.texture) scene.environment = null
        target.dispose()
      }
      cache.length = 0
    }
  }
}
