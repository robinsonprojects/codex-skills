---
name: animation-performance
description: Diagnose and fix web animation stutter, rendering churn, and expensive paint or layout work. Use for choppy transitions, drag latency, frame-budget investigation, or animation-specific profiling; not general algorithm optimization or visual redesign.
license: MIT
---

# Animation Performance

Identify the work that makes an animation miss its intended cadence, then make the smallest change supported by evidence. Preserve application behavior, accurate readings, accessibility, and the purpose of the motion.

## Establish the symptom

Inspect project instructions, rendering stack, installed package versions, relevant animation code, and existing measurements. Identify the affected interaction, device/browser, content size, and what else runs during the animation. Distinguish a slow response before motion starts from dropped frames while it runs.

For a review, return findings without silently editing the application. For an authorized fix, diagnose, implement, and verify within scope without adding an approval step. Existing libraries and native browser capabilities are the starting point; do not install an animation library or upgrade dependencies solely on a fixed recommendation.

Read [the diagnostic reference](references/diagnostics.md) for relevant causes and measurement choices. Check current official documentation for package- or browser-specific acceleration claims; guidance tied to a particular version is not a universal guarantee.

## Trace and measure

For CSS motion, use the motion checker in `$authored-web-design` when available to choose what to trace. Compare the same state in normal and reduced motion, including after dismissal. A loop count or long duration alone tells you neither the cost nor whether the movement is useful.

List the moving element, properties, driver (CSS, WAAPI, library, or frame loop), trigger, and concurrent work. Expand `transition: all` and library shorthands into actual changed properties where possible. Separate suspected causes from observations confirmed by profiling.

Use available performance tooling to reproduce the affected interaction under representative content and load. Record the environment, scenario, and relevant trace observations. At 60 Hz, a refresh interval is about 16.7 ms; at 120 Hz, about 8.3 ms. The application's available work budget can be smaller. Do not promise a fixed frame rate based on code inspection or a fast laptop.

Prioritize unnecessary layout/paint, busy-main-thread contention, frame-by-frame framework rendering, inherited style invalidation, and oversized surfaces or effects. Add `will-change` only for a demonstrated promotion-related issue or a measured benefit; it is not a general repair for layout work or blocking JavaScript.

## Apply a supported fix

- Prefer transforms or opacity when they preserve the intended layout, hit targets, and visual meaning. A translated sidebar that overlays content is not equivalent to one that must reflow it; scaled text is not a substitute for a correctly sized layout.
- Keep per-frame animation values outside broad component state when possible. Isolate the moving layer or use existing motion values/refs. Keep semantic state and accessible readouts accurate without flooding announcements.
- Use CSS or WAAPI for suitable transitions; acceleration depends on the properties, effects, browser, and version. A model-driven SVG/canvas scene may need a frame loop. Do not remove it merely because it uses JavaScript.
- Reduce avoidable affected nodes, repeated layout reads/writes, paint area, and inactive work. Check effects, shadows, blur, and device pixel ratio when a trace implicates them; avoid fixed magic thresholds.
- Keep essential explanatory motion, a shared model/clock, deterministic reset and scrubbing, and useful reduced-motion behavior. Do not apply a blanket short UI duration to a narrated mechanism or playback sequence.

## Verify and report

Repeat the same scenario after a fix with comparable content, viewport, device, and tooling. Inspect interaction correctness, rapid reversal/retrigger, reset, normal and difficult data, and reduced motion where affected. Run relevant project checks. A faster trace does not establish a correct interface.

Report the location, cause and evidence, change, and actual verification. Separate code-confirmed problems, measured results, visual observations, and unresolved device testing. If profiling or browser access is unavailable, deliver useful static analysis or scoped fixes and state exactly what remains unmeasured. Never claim smoothness, a percentage speedup, or a target frame rate without supporting measurements.

Source version, license, and local adaptations: [provenance](references/provenance.md).
