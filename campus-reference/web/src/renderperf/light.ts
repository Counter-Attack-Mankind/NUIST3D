import type { DirectionalLight, HemisphereLight, Scene, Vector3, WebGLRenderer } from 'three'

type Sky = {
  night: number, glow: number, cloud: number, rainRate: number, storm: number
}

/** Operates on the single existing key, hemisphere and environment.
 * No extra light slots, geometry, post-processes or per-frame allocations.
 */
export class Daylight {
  private readonly balance: boolean
  private readonly stable: boolean
  private readonly throttle: boolean
  private readonly cloudStart: boolean
  private readonly exposure: number
  private pending = false
  private last = -Infinity

  constructor(params = new URLSearchParams()) {
    this.balance = params.get('lightBalance') !== 'off' && params.get('daylight') !== 'off'
    this.stable = params.get('stableShadow') !== 'off'
    this.throttle = params.get('shadowBudget') !== 'off'
    this.cloudStart = params.get('sky') === 'cloud' || params.has('video') && !params.has('sky')
    const exposure = Number(params.get('fixedExposure'))
    this.exposure = exposure > 0 && exposure <= 4 ? exposure : 0
  }

  /** Call once immediately after weather() resets the frame's intensities.
   * Add only daylight deltas. The lightning terms are independent and remain
   * intact, as do the fog, sun direction, dusk tint and automatic exposure.
   */
  apply(scene: Scene, renderer: WebGLRenderer, sun: DirectionalLight, hemi: HemisphereLight, sky: Sky) {
    if (this.exposure) renderer.toneMappingExposure = this.exposure
    if (!this.balance) return
    const {night, glow, cloud, rainRate, storm} = sky
    const day = (1 - night) * (1 - glow)
    // Undo the second cloud attenuation inherited from sky=cloud's different
    // initial light strengths. Weather is now the source of cloud attenuation.
    sun.intensity += day * (1 - .84 * cloud) * ((this.cloudStart ? 2.05 - .66 : 0) - .18 * cloud)
    hemi.intensity += day * (1 - .16 * rainRate - .12 * storm) *
      ((this.cloudStart ? 1.5 - 2.04 : 0) + .17 * cloud) + .028 * night
    scene.environmentIntensity += (.007 + .009 * cloud + .003 * rainRate) * day + .002 * night
    sun.shadow.intensity = 1 - .24 * cloud
    sun.shadow.radius = 1 + .42 * cloud
  }

  /** Delay only noncritical LOD changes. Coalesce invalidations without losing
   * the final one when movement stops or the frame budget changes.
   */
  refresh(seconds: number, minInterval: number, changed: boolean, critical: boolean) {
    this.pending ||= changed
    if (!critical && (!this.pending ||
      this.throttle && seconds >= this.last && seconds - this.last < minInterval)) return false
    this.pending = false
    this.last = seconds
    return true
  }

  /** Align the target in shadow-camera space. Rounding world XZ would still
   * cause subpixel drift under oblique sun. Leave the unsnapped motion anchor
   * alone so that the caller's distance-based invalidation remains exact.
   */
  place(sun: DirectionalLight, vector: Vector3, anchor: Vector3) {
    const target = sun.target.position.copy(anchor)
    const {x, y, z} = vector
    const horizontal = Math.sqrt(x*x + z*z)
    if (this.stable && horizontal > 1e-6) {
      const shadow = sun.shadow, cam = shadow.camera
      const dx = (cam.right - cam.left) / shadow.mapSize.x
      const dy = (cam.top - cam.bottom) / shadow.mapSize.y
      const length = Math.sqrt(horizontal*horizontal + y*y)
      // Three's default Y-up lookAt basis, projected onto the map plane.
      const rx = z / horizontal, rz = -x / horizontal
      const ux = rz * y / length, uy = horizontal / length, uz = -rx * y / length
      const right = rx * anchor.x + rz * anchor.z
      const up = ux * anchor.x + uy * anchor.y + uz * anchor.z
      const dr = Math.round(right / dx) * dx - right
      const du = Math.round(up / dy) * dy - up
      target.x += dr * rx + du * ux
      target.y += du * uy
      target.z += dr * rz + du * uz
      // Scale normal offset with the actual world size of a texel.
      shadow.normalBias = Math.min(.072, .82 * Math.max(dx, dy))
    }
    sun.position.copy(vector).add(target)
  }
}
