/** One shared budget for an entire submitted main frame, including all passes. */
export type Rate = 60 | 90 | 120
export type Target = 'auto' | Rate

// Ratios apply to distant detail only. Scale is relative to the user's explicit
// pixel ratio and is exposed only in adaptive mode, after all cheaper changes.
function profileFor(fps: Rate, level: number) {
  return Object.freeze({
    fps, level, budgetMs: 1000 / fps,
    reflectionSeconds: level === 0 ? .102 : level === 1 ? .146 : .19,
    reflectionDistance: level === 0 ? 106 : level === 1 ? 82 : 62,
    shadowSeconds: level < 2 ? 0 : level === 2 ? .084 : .126,
    foliage: level < 3 ? 1 : .82,
    ripples: level < 3 ? 1 : .66,
    scale: level < 4 ? 1 : level === 4 ? .93 : .86
  })
}

export type Profile = ReturnType<typeof profileFor>

export class RenderBudget {
  private current = profileFor(60, 0)
  private minimum = 0
  private dynamic = false
  private last = NaN
  private elapsed = 0
  private count = 0
  private slow = 0
  private spare = 0

  constructor(target: Target = 'auto', adaptive = false) {
    this.configure(target, adaptive)
  }

  get profile() { return this.current }
  get adaptive() { return this.dynamic }

  configure(target: Target, adaptive: boolean) {
    // Auto starts conservatively at 60. Don't infer panel Hz from slow frames.
    const fps = target === 'auto' ? 60 : target
    if (fps !== 60 && fps !== 90 && fps !== 120) throw RangeError('Unsupported frame budget')
    this.minimum = fps === 60 ? 0 : fps === 90 ? 1 : 3
    this.current = profileFor(fps, this.minimum)
    this.dynamic = adaptive
    this.resetClock()
    return this.current
  }

  resetClock() {
    this.last = NaN
    this.elapsed = this.count = this.slow = this.spare = 0
  }

  /** Call once per submitted moving view. True means the profile changed.
   * Submit the same monotonic timestamps to replay a policy trace offline.
   * Interruptions reset adaptation only. FrameMeter keeps the raw intervals.
   */
  tick(now: number): boolean {
    if (!this.dynamic) return false
    const ms = now - this.last
    if (!Number.isFinite(ms) || ms <= 0 || ms > 1000) {
      this.resetClock()
      this.last = now
      return false
    }
    this.last = now
    this.elapsed += ms
    this.count++
    if (this.elapsed < 500 - 1e-6) return false
    const {budgetMs, level, fps} = this.current
    const ratio = this.elapsed / (this.count * budgetMs)
    // A half-second window suppresses isolated jitter and rate quantization.
    // The acceptance test is deliberately stricter than this control loop.
    this.slow = ratio > 1.01 ? this.slow + this.elapsed : 0
    this.spare = ratio < .88 ? this.spare + this.elapsed : 0
    this.elapsed = this.count = 0
    const step = this.slow >= 3000 - 1e-6 && level < 5 ? 1 :
      this.spare >= 10000 - 1e-6 && level > this.minimum ? -1 : 0
    if (!step) return false
    this.current = profileFor(fps, level + step)
    this.slow = this.spare = 0
    return true
  }
}
