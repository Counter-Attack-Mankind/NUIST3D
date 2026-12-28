import type {WebGLRenderer} from 'three'

type Timer = {TIME_ELAPSED_EXT: number, GPU_DISJOINT_EXT: number}
type Pending = {frame: number, query: WebGLQuery}

/** Optional diagnostic pass, independent of the submission cadence meter.
 * Wrap draw(), including shadows and reflections. Poll once per frame OUTSIDE
 * the timed section. Missing or invalid GPU samples must stay unmeasured.
 */
export class FrameProbe {
  private readonly renderer: WebGLRenderer
  private readonly gl?: WebGL2RenderingContext
  private readonly timer?: Timer
  private readonly pending: Pending[] = []
  private query: WebGLQuery | null = null
  private counting = false
  private frame = 0
  private auto = true
  private start = 0
  private calls = 0
  private triangles = 0
  private closed = false

  constructor(renderer: WebGLRenderer, gpu = false) {
    this.renderer = renderer
    if (gpu) {
      const gl = renderer.getContext()
      if ('createQuery' in gl) {
        this.gl = gl
        this.timer = gl.getExtension('EXT_disjoint_timer_query_webgl2') ?? undefined
      }
    }
  }

  get gpuAvailable() { return !!this.timer && !this.closed }

  begin() {
    if (this.closed || this.counting) throw Error('Invalid frame probe start')
    const {gl, timer} = this
    if (gl && timer && this.pending.length < 8 && !gl.isContextLost() &&
        !gl.getQuery(timer.TIME_ELAPSED_EXT, gl.CURRENT_QUERY)) {
      this.query = gl.createQuery()
      if (this.query) gl.beginQuery(timer.TIME_ELAPSED_EXT, this.query)
    }
    const info = this.renderer.info
    this.auto = info.autoReset
    if (this.auto) info.reset()
    info.autoReset = false
    this.calls = info.render.calls
    this.triangles = info.render.triangles
    this.counting = true
    this.start = performance.now()
  }

  end() {
    const cpuSubmitMs = performance.now() - this.start
    if (!this.counting) throw Error('Invalid frame probe end')
    const info = this.renderer.info
    info.autoReset = this.auto
    this.counting = false
    const frame = ++this.frame
    if (this.query && this.gl && this.timer) {
      this.gl.endQuery(this.timer.TIME_ELAPSED_EXT)
      this.pending.push({frame, query: this.query})
      this.query = null
    }
    return {
      frame, cpuSubmitMs,
      calls: info.render.calls - this.calls,
      triangles: info.render.triangles - this.triangles,
      geometries: info.memory.geometries, textures: info.memory.textures,
      programs: info.programs?.length ?? null
    }
  }

  poll() {
    if (this.counting) throw Error('Poll outside the submitted frame')
    const results: {frame: number, gpuMs: number}[] = []
    const {gl, timer, pending} = this
    if (!gl || !timer || !pending.length) return results
    if (gl.isContextLost() || gl.getParameter(timer.GPU_DISJOINT_EXT)) {
      this.drop()
      return results
    }
    while (pending.length && gl.getQueryParameter(pending[0].query, gl.QUERY_RESULT_AVAILABLE)) {
      const {query, frame} = pending.shift()!
      const ns = gl.getQueryParameter(query, gl.QUERY_RESULT)
      gl.deleteQuery(query)
      if (Number.isFinite(ns) && ns > 0) results.push({frame, gpuMs: ns/1e6})
    }
    return results
  }

  private drop() {
    for (const item of this.pending) this.gl?.deleteQuery(item.query)
    this.pending.length = 0
  }

  dispose() {
    if (this.counting) this.end()
    this.closed = true
    this.drop()
  }
}
