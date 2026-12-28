// Call once after submitting the entire main view. This measures the app's
// submission cadence, not GPU execution time or compositor presentation.
export function summarizeFrames(ms: readonly number[]) {
  if (!ms.length || ms.some(x => !Number.isFinite(x) || x <= 0)) throw Error('Invalid intervals')
  const sorted = [...ms].sort((a,b) => a-b)
  const n = sorted.length
  const sum = (xs: number[]) => xs.reduce((a,b) => a+b, 0)
  const durationMs = ms.reduce((a,b) => a+b, 0)
  const percentile = (q:number) => sorted[Math.ceil(n*q)-1]!
  const slow = sorted.slice(-Math.ceil(n/100))
  return {
    intervals:n, durationMs, averageFPS:1000*n/durationMs,
    slowest1PercentFPS:1000*slow.length/sum(slow),
    p50Ms:percentile(.50), p95Ms:percentile(.95), p99Ms:percentile(.99),
    worstMs:sorted[n-1]!, over50:sorted.filter(x=>x>50).length,
    over100:sorted.filter(x=>x>100).length,
  }
}
export class FrameMeter {
  private first?: number
  private last?: number
  private start?: number
  private intervals: number[] = []
  private finished = false
  private invalid = false
  invalidate() { if (!this.finished) this.invalid = true }
  tick(now = performance.now()) {
    if (this.finished || this.invalid) return
    if (!Number.isFinite(now) || (this.last !== undefined && now <= this.last)) {
      this.invalidate()
      throw Error('Non-increasing clock. Restart sample.')
    }
    this.first ??= now
    const previous = this.last
    this.last = now
    if (now-this.first < 10000) return
    if (this.start === undefined || previous === undefined) {
      this.start = now
      return
    }
    this.intervals.push(now-previous)
    if (now-this.start < 30000) return
    this.finished = true
    return { ...summarizeFrames(this.intervals), rawMs:this.intervals }
  }
}
