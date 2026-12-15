# Animation diagnostics

Match a symptom to evidence before editing. Test the affected browser and installed library version; the entries below are hypotheses to investigate.

| Symptom | Inspect | Possible response |
|---|---|---|
| Geometry changes trigger repeated layout | Performance trace, layout invalidations, animated dimensions/position | Use transforms if behavior stays equivalent, or isolate/reduce the necessary layout work |
| Shadow or blur degrades with element size | Paint events, raster cost, layer size, GPU/memory pressure | Reduce paint area/effect cost; compare an equivalent layered effect; measure across supported engines |
| Stutter during navigation or hydration | Long tasks overlapping the animation | Reduce/schedule blocking work; hand suitable properties to CSS/WAAPI; remeasure |
| Drag slows as child count grows | Component commits, inherited CSS-variable updates, selector/style invalidation | Update the narrow moving layer directly; inspect the trace rather than banning all CSS variables |
| React renders at input/frame cadence | Profiler commits from pointer/scroll/rAF state updates | Use refs or existing motion values for transient visual state; retain semantic state updates where needed |
| Frame loop reads and writes layout repeatedly | `getBoundingClientRect`/computed-style reads interleaved with style writes | Measure stable bounds once or batch reads before writes; refresh on real layout changes |
| Idle scene consumes resources | Loops/timers while hidden or offscreen, unbounded pixel ratio, excess moving nodes | Pause unused work, cap suitable rendering costs, and resume without corrupting the clock |
| Element flickers at start/end | Layer promotion, font/raster changes, conflicting transforms | Reproduce and isolate; consider targeted `will-change` only if supported by evidence |
| Claimed acceleration fails under load | Actual animated property, compositing reasons, browser/package version | Check current official docs and inspect the trace; a CSS/WAAPI API choice alone proves little |

Transforms and opacity often avoid layout, but not every use is automatically composited or cheap. Filters, clipping, large layers, overlapping content, and memory pressure can change the cost. Layout animation can also be acceptable at bounded scale. Preserve correctness and measure the actual path.

Use CPU throttling to explore CPU sensitivity, not to claim testing on a low-end phone: it does not reproduce that phone's GPU, memory, browser chrome, or touch behavior. Remote device profiling is useful when available; otherwise list it as unverified.

For before/after evidence, keep scenario, data volume, viewport, and capture method comparable. Distinguish initialization from steady-state interaction. Report the relevant long task, layout/paint event, commit count, or frame observation rather than a broad invented benchmark. Prefer repeated comparable traces when a timing conclusion is noisy.

When reducing or removing animation, inspect its lifecycle dependencies: hidden initial opacity/transforms, `animationend`/`transitionend` callbacks, unmount/focus timing, pointer blocking, delayed content, timers, and motion values used elsewhere. Make the final state reachable when animation is skipped. Recheck layout shifts that the animation may have masked.

For explanatory dashboards and figures, separate authoritative model/readout values from visual interpolation. Optimize rendering without changing timestamps, units, computed values, reset determinism, or the sequence being taught.

Adapted from Emil Kowalski's Animation Performance and Remove Animations guidance; see [provenance](provenance.md) and [MIT notice](../LICENSE).
