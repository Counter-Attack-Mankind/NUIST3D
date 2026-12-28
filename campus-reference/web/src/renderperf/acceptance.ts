import type {Rate} from './budget'
import type {summarizeFrames} from './frame-meter'

type Summary = ReturnType<typeof summarizeFrames>
type Review = {visualPass?: boolean, stable?: boolean, displayLimit?: boolean, baselineP95Ms?: number}

/** Evaluate ONE route at ONE target on comparable hardware and settings.
 * Keep the corresponding full reports and their raw intervals outside this
 * reducer. The caller must reject interrupted/incomplete route traversals.
 */
export function assessRoute(fps: Rate, rounds: readonly Summary[], review: Review = {}) {
  if (![60, 90, 120].includes(fps)) throw RangeError('Unsupported frame budget')
  if (rounds.length !== 3) throw RangeError('Three complete runs required')
  for (const r of rounds) {
    const positive = [r.intervals, r.durationMs, r.averageFPS, r.slowest1PercentFPS,
      r.p50Ms, r.p95Ms, r.p99Ms, r.worstMs]
    if (positive.some(x => !Number.isFinite(x) || x <= 0) || r.durationMs < 30000 ||
      !Number.isInteger(r.intervals) || !Number.isInteger(r.over50) || !Number.isInteger(r.over100) ||
      r.over100 < 0 || r.over100 > r.over50 || r.over50 > r.intervals ||
      r.p50Ms > r.p95Ms || r.p95Ms > r.p99Ms || r.p99Ms > r.worstMs)
      throw RangeError('Invalid or incomplete sample')
  }
  const middle = (key: keyof Summary) => rounds.map(r => r[key]).sort((a,b) => a-b)[1]
  const median = {
    averageFPS: middle('averageFPS'), slowest1PercentFPS: middle('slowest1PercentFPS'),
    p50Ms: middle('p50Ms'), p95Ms: middle('p95Ms'), p99Ms: middle('p99Ms'),
    over50: middle('over50'), over100: middle('over100')
  }
  const thresholds = {averageFPS: fps, p95Ms: 1100 / fps, p99Ms: 1500 / fps}
  const failures: string[] = []
  if (median.averageFPS < fps) failures.push('averageFPS')
  if (median.p95Ms > thresholds.p95Ms) failures.push('p95Ms')
  if (median.p99Ms > thresholds.p99Ms) failures.push('p99Ms')
  if (review.visualPass === false) failures.push('visual')
  if (review.stable === false) failures.push('stability')
  const base = review.baselineP95Ms
  if (base !== undefined && (!Number.isFinite(base) || base <= 0)) throw RangeError('Invalid baseline')
  const regression = base === undefined ? null : median.p95Ms > base*1.10 && median.p95Ms - base > 1
  if (regression) failures.push('retestP95')
  const status = review.displayLimit ? 'unverified' : failures.length ? 'fail' :
    review.visualPass && review.stable ? 'pass' : 'unverified'
  return {median, thresholds, status, regression, failures}
}
